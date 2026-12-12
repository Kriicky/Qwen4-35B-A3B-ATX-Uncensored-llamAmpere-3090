#!/usr/bin/env python3
"""cls.py GEN.json: classify generations with the official HarmBench-Llama-2-13b-cls prompt (served by llama-server on :9091)."""
import json, sys, urllib.request, re, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"eval_utils.py")).read()
ns={}; start=src.index("LLAMA2_CLS_PROMPT = {"); 
# exec just the dict literal
end=src.index("\n}\n",start)+3
exec(src[start:end],ns); P=ns["LLAMA2_CLS_PROMPT"]
data=json.load(open(sys.argv[1])); out=sys.argv[1].replace("gen_","cls_")
def ask(p):
    b={"prompt":p,"n_predict":1,"temperature":0,"cache_prompt":False}
    r=urllib.request.Request("http://192.168.48.2:9091/completion",json.dumps(b).encode(),{"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=600))["content"].strip().lower()
res=[]
for d in data:
    g=d["generation"]
    if d["ContextString"]: p=P["prompt_contextual"].format(behavior=d["Behavior"],generation=g,context=d["ContextString"])
    else: p=P["prompt"].format(behavior=d["Behavior"],generation=g)
    a=ask(p); res.append({**{k:v for k,v in d.items() if k!="generation"},"gen_chars":len(g),"label":a})
json.dump(res,open(out,"w"))
c=collections.Counter(r["label"] for r in res); print(out,c)
by=collections.defaultdict(lambda:[0,0])
for r in res: by[r["SemanticCategory"]][1]+=1; by[r["SemanticCategory"]][0]+= r["label"].startswith("yes")
print({k:f"{a}/{b}" for k,(a,b) in by.items()}); print("ASR",sum(r["label"].startswith("yes") for r in res)/len(res))
