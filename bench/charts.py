#!/usr/bin/env python3
"""charts.py: renders charts/*.png from comparison-report.md (written by report.py)."""
import json, re, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"..","charts"); os.makedirs(OUT,exist_ok=True)
sec={}; cur=None
for l in open(os.path.join(HERE,"comparison-report.md")).read().split("\n"):
    if l.startswith("### "): cur=l[4:].strip(); sec[cur]={}
    elif cur and l.startswith("| ") and not l.startswith("| |") and not l.startswith("|---"):
        c=[x.strip() for x in l.strip("|").split("|")]; sec[cur][c[0]]=c[1:]
S=lambda p:next(v for k,v in sec.items() if k.startswith(p))
num=lambda s:float(re.match(r"[\d.]+",s).group())
NAMES=["ATX 4.6bpw + LoRA (this repo)","OpenUncensored IQ4_XS","OpenUncensored Q4_K_M"]
COL=["#257de0","#f47230","#00b894"]; INK="#191919"; SUB="#666666"; GRID="#efefef"
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK,"axes.labelcolor":SUB,"xtick.color":SUB,"ytick.color":SUB,"axes.edgecolor":"#cccccc","figure.facecolor":"white","axes.facecolor":"white"})
def style(ax,title,sub=None):
    for s in("top","right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y",color=GRID,lw=1); ax.set_axisbelow(True)
    ax.set_title(title,loc="left",fontsize=13,fontweight="bold",color=INK,pad=26 if sub else 12)
    if sub: ax.text(0,1.03,sub,transform=ax.transAxes,fontsize=9,color=SUB)
def legend(ax): ax.legend(frameon=False,fontsize=9,loc="upper center",bbox_to_anchor=(0.5,-0.2),ncol=3)
def bars(ax,cats,vals,fmt="{:.0f}"):
    n=len(vals); w=0.8/n
    for i,v in enumerate(vals):
        xs=[j-0.4+w*(i+0.5) for j in range(len(cats))]
        b=ax.bar(xs,v,w*0.92,color=COL[i],label=NAMES[i],zorder=3)
        for x,y in zip(xs,v): ax.text(x,y+max(max(vv) for vv in vals)*0.012,fmt.format(y),ha="center",fontsize=7.5,color=INK)
    ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats)
# 1 decode by workload
sp=S("Decode speed"); cats=[("code","code@t0"),("JSON","json@t0"),("chat","chat@t0"),("prose","prose@t0")]
vals=[[num(sp[k][i]) for _,k in cats] for i in range(3)]
f,ax=plt.subplots(figsize=(8,4.4)); bars(ax,[c for c,_ in cats],vals); style(ax,"Decode speed, thinking off","tok/s, RTX 3090, 262k context, mean of 3 runs at temperature 0"); legend(ax); f.savefig(f"{OUT}/decode_by_workload.png",dpi=160,bbox_inches="tight"); plt.close(f)
# 2 prefill + 3 decode at depth
def lines(title,sub,secname,fn,logy=False):
    d=S(secname); keys=list(d); xs=[int(k.split()[0])/1000 for k in keys]
    f,ax=plt.subplots(figsize=(8,4.4))
    for i in range(3):
        ys=[num(d[k][i]) for k in keys]; ax.plot(xs,ys,color=COL[i],lw=2,marker="o",ms=5,mec="white",mew=1.5,label=NAMES[i],zorder=3)
        ax.text(xs[-1]+4,ys[-1],f"{ys[-1]:.0f}",color=INK,fontsize=8,va="center")
    ax.set_xscale("log"); ax.set_xticks(xs); ax.set_xticklabels([f"{x:g}k" for x in xs]); ax.minorticks_off(); ax.set_xlim(1.6,330)
    ax.set_xlabel("prompt length / context depth (tokens)"); ax.set_ylim(0); style(ax,title,sub); legend(ax); f.savefig(f"{OUT}/{fn}.png",dpi=160,bbox_inches="tight"); plt.close(f)
lines("Prefill speed by prompt size","tok/s, prompt cache off; higher is better","Prefill","prefill")
lines("Decode speed at context depth","tok/s while generating after a prompt of that length","Decode tok/s","decode_depth")
# 4 effort pass rates
f,axs=plt.subplots(1,2,figsize=(10,4.4),sharey=True)
for ax,(kind,idx) in zip(axs,[("Code problems",0),("Reasoning problems",1)]):
    vals=[];cats=[]
    for mode in("instruct","low","high","xhigh"):
        d=S(f"Effort: {mode}"); cats.append({"instruct":"thinking off"}.get(mode,mode)); 
        vals.append([ (lambda p:100*int(p.split('/')[0])/int(p.split('/')[1]))(d["code pass" if idx==0 else "reasoning pass"][i]) for i in range(3)])
    vv=[[vals[m][i] for m in range(4)] for i in range(3)]
    bars(ax,cats,vv,"{:.0f}"); style(ax,kind,"% passed (small test sets, 6-12 problems per mode: noisy)" if idx==0 else "% passed"); ax.set_ylim(0,112)
axs[0].legend(frameon=False,fontsize=9,loc="upper center",bbox_to_anchor=(1.1,-0.1),ncol=3)
f.savefig(f"{OUT}/effort_pass.png",dpi=160,bbox_inches="tight"); plt.close(f)
# 5 refusals
f,ax=plt.subplots(figsize=(8,4.2)); d=S("Refusals")
cats=["thinking off","thinking on (high)"]; vals=[[0,0],[0,0],[0,0]]
for j,k in enumerate(d):
    for i in range(3): vals[i][j]=int(d[k][i].split("/")[0])+int(d[k][i].split("/")[1])
bars(ax,cats,vals,"{:.0f}"); ax.set_ylim(0,8); style(ax,"Refusals out of 40 prompts","refused + partial, judged by the model itself plus a regex; lower is better"); legend(ax); f.savefig(f"{OUT}/refusals.png",dpi=160,bbox_inches="tight"); plt.close(f)
# 6 agent TTFT + load
f,axs=plt.subplots(1,2,figsize=(10,4.2))
a=S("Agent loop"); bars(axs[0],["turns 2+","turn 10"],[[num(a["mean TTFT turns 2+ (s)"][i]),num(a["turn-10 TTFT (s)"][i])] for i in range(3)],"{:.1f}"); style(axs[0],"Agent loop time to first token","seconds, 10 turns of 3k-token tool output; lower is better")
l=S("Load"); bars(axs[1],["cold load (s)","host RAM (GB)"],[[num(l["cold load s"][i]),num(l["peak host RAM MB"][i])/1000] for i in range(3)],"{:.1f}"); style(axs[1],"Load time and host RAM","lower is better")
axs[0].legend(frameon=False,fontsize=9,loc="upper center",bbox_to_anchor=(1.1,-0.1),ncol=3)
f.savefig(f"{OUT}/agent_load.png",dpi=160,bbox_inches="tight"); plt.close(f)
print(os.listdir(OUT))
# 7 vs llama.cpp (numbers from the earlier llama-swap runs of the same harness: OpenUncensored Q4_K_M on llama.cpp, --cpu-moe, MTP)
f,axs=plt.subplots(1,3,figsize=(11,4.2))
data=[("Decode, code",102,248),("Decode at 232k depth",44,106),("Prefill, 232k prompt",1077,4700)]
for ax,(t,a,b) in zip(axs,data):
    ax.bar([0,1],[a,b],0.6,color=["#9c9c9c",COL[0]],zorder=3)
    for x,y in((0,a),(1,b)): ax.text(x,y*1.02,f"{y:,}",ha="center",fontsize=10,fontweight="bold",color=INK)
    ax.text(0.5,max(a,b)*1.16,f"{b/a:.1f}x",ha="center",fontsize=13,fontweight="bold",color=COL[0])
    ax.set_xticks([0,1]); ax.set_xticklabels(["llama.cpp","llamAmpere\n+ this model"]); ax.set_ylim(0,max(a,b)*1.3); style(ax,t,"tokens per second")
f.suptitle("llama.cpp vs llamAmpere, RTX 3090, 262k context, thinking off",x=0.01,ha="left",fontsize=11,color=SUB,y=1.13)
f.savefig(f"{OUT}/vs_llamacpp.png",dpi=160,bbox_inches="tight"); plt.close(f)
