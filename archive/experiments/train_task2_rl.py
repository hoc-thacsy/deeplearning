"""Nested Task 2 comparison. REINFORCE updates the LoRA matrices and classification head."""
import argparse
import hashlib
from statistics import mean, pstdev

from src.models import finetune_task2 as ft
import torch
from torch import nn
from torch.nn import functional as F
from safetensors.torch import save_file

from src.grading.refined import write
from src.experiments.task2_protocol import DEST, normalize, signals, check_folds, partition, score
from src.quickcheck import require

SEEDS=(42,43,44)
STEPS=40
WARMUP=20
DRAWS=32
THRESHOLDS=(.3,.4,.5,.6,.7)
NEURAL=("head","lora","lora_rl")
METHODS=(*NEURAL,"diagnostics","fusion","fusion_rl")


def reinforce(logits,y):
    """A bandit action samples the entire training matrix.

    Per-column credit assignment for additive macro F1. Every column also sees
    the global micro F1. A leave-one-draw-out baseline excludes the current action.
    """
    with torch.no_grad():
        actions=torch.bernoulli(logits.sigmoid().expand(DRAWS,-1,-1))
        tp=(actions*y).sum(1)
        den=actions.sum(1)+y.sum(0)
        per_label=2*tp/den.clamp_min(1)
        micro=2*tp.sum(1,keepdim=True)/den.sum(1,keepdim=True).clamp_min(1)
        rewards=.85*per_label/10+.15*micro
        advantage=(rewards-rewards.mean(0))*DRAWS/(DRAWS-1)
    logp=-F.binary_cross_entropy_with_logits(logits.expand_as(actions),actions,reduction="none").sum(1)
    return -(advantage*logp).sum(1).mean()


def fit(norm,a,r,t,method,seed):
    torch.manual_seed(seed)
    net=ft.Task2Adapter(norm,a.size(-1),r.size(-1),method!="head")
    base=norm(r).mean(1)
    net.center.copy_(base.mean(0))
    net.scale.copy_(base.std(0).clamp_min(.05))
    pos=t.sum(0)
    with torch.no_grad():
        net.head.bias.copy_(((pos+1)/(len(t)-pos+1)).log())
    weight=((len(t)-pos)/(pos+1)).clamp(1,8)
    optimizer=torch.optim.AdamW([p for p in net.parameters() if p.requires_grad],lr=.002)
    for step in range(STEPS):
        optimizer.zero_grad()
        logits=net(a,r)
        loss=F.binary_cross_entropy_with_logits(logits,t,pos_weight=weight)
        if method=="lora_rl" and step>=WARMUP:
            loss=.5*loss+.5*reinforce(logits,t)
        require(torch.isfinite(loss).item(),"Non-finite training loss")
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),1.)
        optimizer.step()
    return net.eval()


def diagnostic_logits(x,y,test):
    # Logistic regression with a fixed shrinkage term. Constant columns are ignored.
    center=x.mean(0)
    spread=x.std(0)
    scale=spread.clamp_min(.25)
    def transform(z):
        return (z-center)/scale*(spread>0)
    train=transform(x)
    pos=y.sum(0)
    weight=((len(y)-pos)/(pos+1)).clamp(1,8)
    beta=torch.zeros(x.size(1),10,requires_grad=True)
    bias=((pos+1)/(len(y)-pos+1)).log().requires_grad_()
    optimizer=torch.optim.Adam([beta,bias],lr=.08)
    for _ in range(60):
        optimizer.zero_grad()
        cost=F.binary_cross_entropy_with_logits(train@beta+bias,y,pos_weight=weight)
        (cost+.002*beta.square().sum()).backward()
        optimizer.step()
    return (transform(test)@beta.detach()+bias.detach())


def probabilities(data,train,test,seed):
    norm,acts,res,flags,y=data
    require(set(train).isdisjoint(test),"Overlapping train and test")
    labels=y[train]
    result={}
    for name in NEURAL:
        net=fit(norm,acts[train],res[train],labels,name,seed)
        with torch.no_grad():
            result[name]=net(acts[test],res[test]).sigmoid()
    result["diagnostics"]=diagnostic_logits(flags[train],labels,flags[test]).sigmoid()
    for suffix in ("","_rl"):
        result["fusion"+suffix]=.5*(result["diagnostics"]+result["lora"+suffix])
    return result


def binary(prob,threshold):
    return (prob>=threshold).int().tolist()


def tune(y,prob):
    # Single global threshold. Avoid fitting ten cutoffs to a handful of positives.
    def objective(t):
        s=score(y,binary(prob,t))
        return s["macro"],s["micro"],-abs(t-.5)
    return max(THRESHOLDS,key=objective)


def inner_choices(data,rows,train,seed):
    # Only OOF predictions of the outer-training subset may determine the cutoff.
    inner=partition(rows,train,3)
    preds={name:torch.zeros_like(data[-1]) for name in METHODS}
    for val in inner:
        fit_ids=[i for i in train if i not in val]
        for name,p in probabilities(data,fit_ids,val,seed).items():
            preds[name][val]=p
    y=data[-1][train].int().tolist()
    return {name:tune(y,p[train]) for name,p in preds.items()}


def evaluate(data,rows,bins,seed):
    ids=list(range(len(rows)))
    check_folds(rows,ids,bins)
    final={v:torch.zeros_like(data[-1]) for n in METHODS for v in (n,n+"_tuned")}
    choices=[]
    for val in bins:
        train=[i for i in ids if i not in val]
        cutoff=inner_choices(data,rows,train,seed)
        choices.append(cutoff)
        for name,p in probabilities(data,train,val,seed).items():
            final[name][val]=(p>=.5).float()
            final[name+"_tuned"][val]=(p>=cutoff[name]).float()
    y=data[-1].int().tolist()
    results={k:score(y,v.int().tolist()) for k,v in final.items()}
    return {"cutoffs":choices,"metrics":results,"oof":{k:v.int().tolist() for k,v in final.items()}}


def summarize(runs):
    summary={}
    for name in runs[0]["metrics"]:
        scores=[r["metrics"][name] for r in runs]
        items={k:round(mean(s[k] for s in scores),6)
               for k in ("macro","micro","macro_supported","exact","empty")}
        items["macro_sd"]=round(pstdev(s["macro"] for s in scores),6)
        items["macro_seeds"]=[s["macro"] for s in scores]
        summary[name]=items
    return summary


def export(data,eligible,seq,model):
    # Fixed seed for reproducibility, not the highest-scoring seed.
    norm,a,r,_,y=data
    export_dir=DEST/"experimental"
    export_dir.mkdir(exist_ok=True)
    idx=eligible
    net=fit(norm,a[idx],r[idx],y[idx],"lora_rl",SEEDS[0])
    control=fit(norm,a[idx],r[idx],y[idx],"lora",SEEDS[0])
    displacement=float((net.b.weight.detach()-control.b.weight.detach()).norm())
    require(displacement>0,"RL did not change the LoRA update")
    path=export_dir/"adapter.safetensors"
    save_file(net.state_dict(),path)
    error=ft.verify_reload(model,[seq[i] for i in idx],a[idx],r[idx],path)
    return dict(rows=len(idx),seed=SEEDS[0],b_distance_vs_supervised=displacement,
                reload_error=error,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--threads",type=int,default=2)
    args=parser.parse_args()
    torch.set_num_threads(args.threads)
    torch.use_deterministic_algorithms(True)
    sample,_,stats,manifest,eligible=normalize()
    rows=list(sample.values())
    write(DEST/"normalized.json",manifest)
    write(DEST/"audit.json",stats)
    folder=ft.ROOT/"length_1536"
    folder.mkdir(exist_ok=True,parents=True)
    model,a,r,seq,y,groups,names,lengths=ft.extract(1536,False,folder)
    require(list(groups)==list(sample) and names==stats["labels"] and
            y.int().tolist()==[row["y"] for row in rows],"Input alignment mismatch")
    sig=[signals(row) for row in rows]
    fields=sorted(sig[0])
    flags=torch.tensor([[s[k] for k in fields] for s in sig],dtype=torch.float32)
    data=(model.norm,a,r,flags,y)
    report={"model":ft.MODEL,"revision":ft.REVISION,"device":"cpu","threads":args.threads,
            "torch":torch.__version__,"transformers":ft.transformers.__version__,
            "seed":SEEDS,"steps":STEPS,"warmup":WARMUP,"draws":DRAWS,"thresholds":THRESHOLDS,
            "max_tokens":max(lengths),"flags":fields,"audit":stats}
    splits={"grouped":partition(rows,list(range(len(rows)))),
            "exam":[[i for i,v in enumerate(rows) if v["exam"]==exam]
                    for exam in sorted({v["exam"] for v in rows})]}
    for protocol,bins in splits.items():
        runs=[]
        for seed in SEEDS:
            result=evaluate(data,rows,bins,seed)
            runs.append(result)
            write(DEST/f"{protocol}_{seed}.json",result)
            print(protocol,seed,{k:v["macro"] for k,v in result["metrics"].items()},flush=True)
        report[protocol]=summarize(runs)
        report[protocol+"_folds"]=bins
    report["export"]=export(data,eligible,seq,model)
    write(DEST/"report.json",report)
    print("Adapter verified",report["export"])


if __name__=="__main__":
    main()
