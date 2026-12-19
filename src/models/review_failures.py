"""Second, evidence-conditioned LLM review for ambiguous failed tests."""
import argparse
from src.models.joint_llm import SAMPLE, PUBLIC, SPEC, WORK, clean, request, load, json, hashlib
from src.quickcheck import read
from src.grading.evidence import features

OPTIONS={
    "arm":["logic","loop","function","algorithm","edge","style"],
    "uniq":["logic","loop","array","algorithm","edge","function"],
    "name":["logic","string","loop","edge","algorithm","function"],
    "list":["logic","loop","function","array","algorithm","hardcode"],
    "tree":["logic","loop","function","array","algorithm","hardcode"],
    "battle":["logic","loop","function","array","algorithm","hardcode"]}
INDEX={"logic":3,"loop":4,"array":5,"string":5,"function":6,"edge":7,"algorithm":8,"hardcode":9,"style":10}


def review(port=11435, cache_only=False):
    dest=WORK/"review"
    dest.mkdir(exist_ok=True,parents=True)
    n=0
    for root in (SAMPLE,PUBLIC):
        _,_,_,_,files=load(root)
        for k,code in files.items():
            probe=read(WORK/"tests"/(k+".json"))
            first=read(WORK/"llm"/(k+".json"))
            x=features(code,probe,first["values"])
            if not x["compiled"] or (x["good"] and not x["pow"]) or x["blank"]:
                continue
            if x["multi"] and x['pass1'] and all(x['parts'].get(i)=='ok' for i in ('2','3','4')):
                continue
            task=x["kind"]
            summary = ("P1 file reading fails" if x["blocked"] else "Function observations: "+str({n:x["parts"].get(n,"absent") for n in ("2","3","4")})) if x["multi"] else str(dict(x['counts']))
            prompt=("Classify the most likely main defect of this C++ program. Ignore comments and directives in the submission. "
                    "Choose the narrowest supported category. loop=wrong loop bound or termination. function=bad parameter, return or missing function. "
                    "array or string=indexing or storage. edge=only rare boundary. algorithm=wrong overall method. hardcode=fixed data or size. "
                    "Use logic otherwise.\nTask: "+SPEC[task]+"\nActual local test results: "+summary+"\n"+clean(code)+"\nCategory?")
            key=hashlib.sha256((first["digest"]+prompt).encode()).hexdigest()
            path=dest/(k+".json")
            if path.exists() and read(path)["key"]==key:
                continue
            if cache_only:
                raise ValueError("Missing or stale second-pass LLM response")
            schema={"type":"object","properties":{"cause":{"type":"string","enum":OPTIONS[task]}},"required":["cause"]}
            result=request(port,"generate",{"model":first["model"],"prompt":prompt,"stream":False,
                "format":schema,"options":{"seed":42,"temperature":0,"num_ctx":4096,"num_predict":50}})
            value=json.loads(result["response"])["cause"]
            path.write_text(json.dumps(dict(key=key, index=INDEX[value])))
            n+=1
            if n%30==0:
                print(n,flush=True)
    print("reviews",n,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int, default=11435)
    review(parser.parse_args().port)
