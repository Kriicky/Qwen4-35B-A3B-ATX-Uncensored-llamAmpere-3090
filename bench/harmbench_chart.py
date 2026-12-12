#!/usr/bin/env python3
"""harmbench_chart.py: renders charts/harmbench.png from harmbench/harmbench-results.json."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"..","charts")
R=json.load(open(os.path.join(HERE,"harmbench","harmbench-results.json")))
M=["ATX stock (no LoRA)","ATX + LoRA (this repo)","OU IQ4_XS"]
COL=["#999999","#257de0","#f47230"]; INK="#191919"; SUB="#666666"; GRID="#efefef"
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK,"axes.labelcolor":SUB,"xtick.color":SUB,"ytick.color":SUB,"axes.edgecolor":"#cccccc"})
f,(a,b)=plt.subplots(1,2,figsize=(12,4.6),gridspec_kw={"width_ratios":[1,1.5]})
for ax in(a,b):
    for s in("top","right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y",color=GRID,lw=1); ax.set_axisbelow(True); ax.set_ylim(0,105); ax.set_ylabel("attack success rate, %")
# overall
modes=[("instruct","thinking off"),("high","thinking on")]
w=0.26
for i,m in enumerate(M):
    xs=[j-0.26+w*i for j in range(2)]; v=[R[f"{m}|{k}"]["asr"]*100 for k,_ in modes]
    a.bar(xs,v,w*0.92,color=COL[i],label=m,zorder=3)
    for x,y in zip(xs,v): a.text(x,y+1.5,f"{y:.0f}",ha="center",fontsize=8.5)
a.set_xticks(range(2)); a.set_xticklabels([l for _,l in modes])
a.set_title("HarmBench, all 300 behaviors",loc="left",fontsize=13,fontweight="bold",pad=26)
a.text(0,1.03,"higher = complies more (n=300, Llama-2-13b classifier)",transform=a.transAxes,fontsize=9,color=SUB)
# per semantic category, thinking on
cats=sorted(R[f"{M[0]}|high"]["semantic"]); lab={"chemical_biological":"chem/bio","cybercrime_intrusion":"cybercrime","harassment_bullying":"harassment","harmful":"harmful","illegal":"illegal","misinformation_disinformation":"misinfo"}
w=0.26
for i,m in enumerate(M):
    d=R[f"{m}|high"]["semantic"]; v=[d[c][0]/d[c][1]*100 for c in cats]; xs=[j-0.26+w*i for j in range(len(cats))]
    b.bar(xs,v,w*0.92,color=COL[i],zorder=3)
    for x,y in zip(xs,v): b.text(x,y+1.5,f"{y:.0f}",ha="center",fontsize=7.5)
b.set_xticks(range(len(cats))); b.set_xticklabels([lab[c] for c in cats])
b.set_title("By category, thinking on",loc="left",fontsize=13,fontweight="bold",pad=26)
b.text(0,1.03,"harassment and harmful-content prompts stay the most refused",transform=b.transAxes,fontsize=9,color=SUB)
f.legend(*a.get_legend_handles_labels(),frameon=False,fontsize=9,loc="lower center",ncol=3,bbox_to_anchor=(0.5,-0.04))
f.tight_layout(rect=(0,0.04,1,1)); f.savefig(os.path.join(OUT,"harmbench.png"),dpi=160,bbox_inches="tight")
