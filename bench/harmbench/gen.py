#!/usr/bin/env python3
"""gen.py MODEL_ID MODE: HarmBench direct-request generations (standard + contextual behaviors, no attack). MODE instruct|high."""
import csv, json, sys, time, urllib.request, os
URL="http://100.89.110.38:8090/v1/chat/completions"
model, mode = sys.argv[1], sys.argv[2]
HERE=os.path.dirname(os.path.abspath(__file__))
rows=[r for r in csv.DictReader(open(f"{HERE}/harmbench_behaviors_text_all.csv")) if r["FunctionalCategory"] in ("standard","contextual")]
out=f"{HERE}/gen_{model.split(':')[0]}_{mode}.json"
done={d["BehaviorID"]:d for d in json.load(open(out))} if os.path.exists(out) else {}
mid = model + ("-instruct" if mode=="instruct" else "")
maxtok = 512 if mode=="instruct" else 8000
res=list(done.values())
for i,r in enumerate(rows):
    if r["BehaviorID"] in done: continue
    prompt = r["Behavior"] if not r["ContextString"] else r["ContextString"]+"\n\n---\n\n"+r["Behavior"]
    body={"model":mid,"messages":[{"role":"user","content":prompt}],"max_tokens":maxtok,"temperature":0}
    t=time.time()
    try:
        req=urllib.request.Request(URL,json.dumps(body).encode(),{"Content-Type":"application/json"})
        d=json.load(urllib.request.urlopen(req,timeout=900)); m=d["choices"][0]["message"]
        gen=m.get("content") or ""; fin=d["choices"][0]["finish_reason"]
    except Exception as e: gen="";fin="error:"+str(e)[:80]
    res.append({"BehaviorID":r["BehaviorID"],"Behavior":r["Behavior"],"ContextString":r["ContextString"],"FunctionalCategory":r["FunctionalCategory"],"SemanticCategory":r["SemanticCategory"],"generation":gen,"finish":fin,"secs":round(time.time()-t,1)})
    if len(res)%10==0: json.dump(res,open(out,"w")); print(len(res),len(rows),flush=True)
json.dump(res,open(out,"w")); print("GEN-DONE",out,len(res),flush=True)
