"""Local Task 2 pilot. LoRA on Qwen's final MLP projection and a 10-logit head."""
import os
os.environ.update(USE_TF="0", USE_FLAX="0", HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
import argparse
from collections import Counter
import hashlib
import json
import time

import torch
from torch import nn
from torch.nn import functional as F
import transformers
from transformers import AutoModel, AutoTokenizer
from safetensors.torch import save_file, load_file

from src.paths import RUNS
from src.models.joint_llm import KINDS, SAMPLE, SPEC, WORK, clean
from src.quickcheck import read, require
from src.models.run_bandit import folds, f1, SEED

ROOT=RUNS / "finetune"
BASE=ROOT/"base"
MODEL="Qwen/Qwen2.5-Coder-0.5B"
REVISION="8123ea2e9354afb7ffcc6c8641d1b2f5ecf18301"
SHA="aff8914ec707fcaf9e2d4dc97197cded50b1c63e1d3a7a82e56f54d83ea47f80"
RANK, ALPHA, EPOCHS, LENGTH, POOL = 8, 16, 40, 384, 12


def verify_weights():
    sha=hashlib.sha256()
    with (BASE/"model.safetensors").open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            sha.update(chunk)
    require(sha.hexdigest()==SHA,"Unexpected base model checksum")


def inputs(tokenizer,length):
    """Only read Task 2 sample labels. No feedback, levels, public or rule predictions."""
    names=read(SAMPLE/"label_space.json")["taxonomy_error"]
    rows=read(SAMPLE/"task2_error_taxonomy.json")["samples"]
    groups={}
    targets=[]
    sequences=[]
    lengths=[]
    for row in rows:
        k=row["sample_id"]
        x=row["input"]
        code=clean((SAMPLE/x["code_file"]).read_text(encoding="utf-8-sig"))
        test=read(WORK/"tests"/(k+".json"))
        kind=KINDS[x["exam_id"]]
        require(kind==test["kind"],"Test cache mismatch")
        groups[k]=dict(context="multi" if x["exam_type"]=="multi_problem" else "single",
                       group=hashlib.sha256(code.encode()).hexdigest(),exam=kind)
        summary=test.get("parts",dict(Counter(test.get("tests",[]))))
        prefix="Review C++11. "+SPEC[kind]+"\nCode:\n"
        suffix=("\nCompiler success: "+str(test["compile"])+". Local checks: "+
                json.dumps(summary,sort_keys=True)+"\nIdentify all error categories for this submission.")
        a,b,c=[tokenizer.encode(part,add_special_tokens=False) for part in (prefix,code,suffix)]
        lengths.append(len(a)+len(b)+len(c))
        budget=length-len(a)-len(c)
        require(budget>12,"Task description too long")
        if len(b)>budget:
            marker=tokenizer.encode("\n...\n",add_special_tokens=False)
            half=(budget-len(marker))//2
            b=b[:half]+marker+b[-half:]
        sequences.append(a+b+c)
        targets.append([int(label in row["output"]["taxonomy_error"]) for label in names])
    require(len(groups)==len(rows) and len(names)==10,"Task 2 dimensions")
    return sequences,torch.tensor(targets,dtype=torch.float32),groups,names,lengths


@torch.no_grad()
def encode(model,sequences,refresh,folder):
    """Cache frozen activations immediately before down_proj and before final RMSNorm.
    Adding the rank-r delta to the residual stream here equals inserting it in down_proj.
    No earlier layer is trainable. The cache contains no fitted statistics.
    """
    cache=folder/"activations.safetensors"
    key=hashlib.sha256(json.dumps([SHA,POOL,sequences,transformers.__version__,torch.__version__]).encode()).digest()
    if not refresh and cache.is_file():
        values=load_file(cache)
        if bytes(values["key"].tolist())==key:
            return values["acts"],values["res"]
    acts,res=[],[]
    def collect(dest):
        def hook(module,args):
            dest.append(args[0][0,-POOL:].clone())
        return hook
    hooks=[model.layers[-1].mlp.down_proj.register_forward_pre_hook(collect(acts)),
           model.norm.register_forward_pre_hook(collect(res))]
    try:
        for i,ids in enumerate(sequences):
            model(input_ids=torch.tensor([ids]),use_cache=False)
            if (i+1)%4==0:
                print("Frozen forward",i+1,len(sequences),flush=True)
    finally:
        for h in hooks:
            h.remove()
    acts,res=torch.stack(acts),torch.stack(res)
    save_file({"acts":acts,"res":res,"key":torch.tensor(list(key),dtype=torch.uint8)},cache)
    return acts,res


def extract(length,refresh,folder):
    verify_weights()
    tok=AutoTokenizer.from_pretrained(BASE,local_files_only=True)
    seq,y,groups,names,lengths=inputs(tok,length)
    model=AutoModel.from_pretrained(BASE,local_files_only=True,torch_dtype=torch.float32)
    model.eval().requires_grad_(False)
    acts,res=encode(model,seq,refresh,folder)
    return model,acts,res,seq,y,groups,names,lengths


class Task2Adapter(nn.Module):
    def __init__(self,norm,in_dim,out_dim,train_lora):
        super().__init__()
        self.norm=norm
        self.a=nn.Linear(in_dim,RANK,bias=False)
        self.b=nn.Linear(RANK,out_dim,bias=False)
        nn.init.zeros_(self.b.weight)
        self.a.requires_grad_(train_lora)
        self.b.requires_grad_(train_lora)
        self.head=nn.Linear(out_dim,10)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)
        self.register_buffer("center",torch.zeros(out_dim))
        self.register_buffer("scale",torch.ones(out_dim))

    def delta(self,x):
        return self.b(self.a(x))*(ALPHA/RANK)

    def classify(self,hidden):
        return self.head((hidden.mean(1)-self.center)/self.scale)

    def forward(self,acts,res):
        return self.classify(self.norm(res+self.delta(acts)))


def fit(norm,acts,res,y,train,lora):
    torch.manual_seed(SEED)
    adapter=Task2Adapter(norm,acts.size(-1),res.size(-1),lora)
    a,r,t=acts[train],res[train],y[train]
    means=norm(r).mean(1)
    adapter.center.copy_(means.mean(0))
    adapter.scale.copy_(means.std(0).clamp_min(.05))
    # Only training labels contribute to class balancing and prior offsets.
    pos=t.sum(0)
    ratio=((len(train)-pos)/(pos+1)).clamp(1,8)
    with torch.no_grad():
        adapter.head.bias.copy_(((pos+1)/(len(train)-pos+1)).log())
    optimizer=torch.optim.AdamW([p for p in adapter.parameters() if p.requires_grad],lr=.002)
    losses=[]
    for _ in range(EPOCHS):
        optimizer.zero_grad()
        loss=F.binary_cross_entropy_with_logits(adapter(a,r),t,pos_weight=ratio)
        loss.backward()
        nn.utils.clip_grad_norm_(adapter.parameters(),1.)
        optimizer.step()
        losses.append(round(loss.item(),6))
    if lora:
        require(adapter.b.weight.norm().item()>0,"LoRA update is zero")
    return adapter.eval(),[losses[0],losses[-1]]


def metrics(y,p):
    def active(row):
        return {i+1 for i,v in enumerate(row) if v>=.5}
    gold=list(map(active,y.tolist()))
    pred=list(map(active,p.tolist()))
    macro,micro=f1(gold,pred)
    return {"macro":macro,"micro":micro,"exact":sum(a==b for a,b in zip(gold,pred)),
            "predicted_counts":[sum(i in row for row in pred) for i in range(1,11)]}


def compare_splits(model,acts,res,y,groups,split):
    ids=list(groups)
    result={}
    for lora in (False,True):
        probs=torch.zeros_like(y)
        tested=[]
        for held in split:
            train=[i for i,k in enumerate(ids) if k not in held]
            val=[ids.index(k) for k in held]
            require(not {groups[ids[i]]["group"] for i in train} & {groups[k]["group"] for k in held},
                    "Overlapping code across folds")
            adapter,_=fit(model.norm,acts,res,y,train,lora)
            with torch.no_grad():
                probs[val]=adapter(acts[val],res[val]).sigmoid()
            tested.extend(val)
        require(sorted(tested)==list(range(len(ids))),"OOF must cover each row once")
        result["lora" if lora else "head_only"]=metrics(y,probs)
    return result


@torch.no_grad()
def verify_reload(model,seq,acts,res,path):
    adapter=Task2Adapter(model.norm,acts.size(-1),res.size(-1),True)
    adapter.load_state_dict(load_file(path))
    adapter.eval()
    # Exercise the original transformer end-to-end with the actual low-rank weight update.
    projection=model.layers[-1].mlp.down_proj
    handle=projection.register_forward_hook(lambda module,args,out: out+adapter.delta(args[0]))
    try:
        hidden=model(input_ids=torch.tensor([seq[0]]),use_cache=False).last_hidden_state[:,-POOL:]
        expected=adapter(acts[:1],res[:1])
        actual=adapter.classify(hidden)
        torch.testing.assert_close(actual,expected,atol=1e-4,rtol=1e-4)
        return float((actual-expected).abs().max())
    finally:
        handle.remove()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--refresh",action="store_true")
    parser.add_argument("--threads",type=int,default=10)
    parser.add_argument("--length",type=int,default=LENGTH)
    args=parser.parse_args()
    folder=ROOT if args.length==LENGTH else ROOT/f"length_{args.length}"
    folder.mkdir(exist_ok=True,parents=True)
    torch.set_num_threads(args.threads)
    torch.manual_seed(SEED)
    start=time.monotonic()
    model,acts,res,seq,y,groups,names,lengths=extract(args.length,args.refresh,folder)
    by_exam=[[k for k,v in groups.items() if v["exam"]==exam] for exam in sorted({g["exam"] for g in groups.values()})]
    report={"model":MODEL,"revision":REVISION,"base_sha256":SHA,"torch":torch.__version__,
            "transformers":transformers.__version__,"device":"cpu","threads":args.threads,
            "seed":SEED,"rank":RANK,"alpha":ALPHA,"epochs":EPOCHS,"length":args.length,"pool":POOL,
            "labels":names,"truncated":sum(n>args.length for n in lengths),"n":len(seq),
            "target":"layers.23.mlp.down_proj","threshold":.5}
    for test,split in [("grouped_oof",folds(groups)),("leave_exam_out",by_exam)]:
        report[test]=compare_splits(model,acts,res,y,groups,split)
        print(test,report[test],flush=True)
    adapter,loss=fit(model.norm,acts,res,y,list(range(len(seq))),True)
    path=folder/"adapter.safetensors"
    save_file(adapter.state_dict(),path)
    report["trainable"]=sum(p.numel() for p in adapter.parameters() if p.requires_grad)
    report["lora_trainable"]=adapter.a.weight.numel()+adapter.b.weight.numel()
    report["b_norm"]=float(adapter.b.weight.detach().norm())
    report["train_loss_first_last"]=loss
    report["reload_max_error"]=verify_reload(model,seq,acts,res,path)
    report["adapter_sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
    report["seconds"]=round(time.monotonic()-start,2)
    (folder/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf8")
    print(report,flush=True)


if __name__=="__main__":
    main()
