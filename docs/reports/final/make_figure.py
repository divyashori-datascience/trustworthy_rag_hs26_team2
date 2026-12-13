import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import sys; sys.path.insert(0,'.')
from src.ours.improvement import metrics
d=json.load(open('results/step3_dev_runs/oof_predictions_dev.json'))['q']
S={'b':('Reference confidence (A1)','#257de0','o'),'a':('Our calibrated confidence (A6)','#f47230','s')}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#9aa3ab','axes.labelcolor':'#1d2329','xtick.color':'#5b6772','ytick.color':'#5b6772'})
fig,ax=plt.subplots(1,2,figsize=(8.6,3.5))
for k,(lab,c,mk) in S.items():
    p=np.array([x[0] for x in d[k]]); y=np.array([x[1] for x in d[k]])
    bins=np.minimum((p*5).astype(int),4)
    xs=[p[bins==b].mean() for b in range(5) if (bins==b).sum()>=3]; ys=[y[bins==b].mean() for b in range(5) if (bins==b).sum()>=3]
    ax[0].plot(xs,ys,'-',color=c,lw=2,marker=mk,ms=6,mec='white',mew=1.5,label=f"{lab}  ECE {metrics.ece(p,y):.2f}")
    cov,risk=metrics.risk_coverage(p,y)
    ax[1].plot(cov,risk,'-',color=c,lw=2,label=f"{lab}  AURC {metrics.aurc(p,y):.2f}")
ax[0].plot([0,1],[0,1],'--',color='#9aa3ab',lw=1); ax[0].text(0.2,0.12,'perfect calibration',rotation=37,color='#5b6772',fontsize=8)
ax[0].set(xlabel='Stated confidence',ylabel='Mean graded correctness',xlim=(0,1),ylim=(0,1)); ax[0].set_title('Reliability diagram',loc='left',fontsize=10,color='#1d2329')
ax[1].set(xlabel='Coverage (share of answers kept, most confident first)',ylabel='Risk (1 − correctness)',xlim=(0,1),ylim=(0,1)); ax[1].set_title('Coverage–risk curve',loc='left',fontsize=10,color='#1d2329')
for a in ax:
    a.grid(color='#e6eaee',lw=0.8); a.set_axisbelow(True)
    for s in ('top','right'): a.spines[s].set_visible(False)
    a.legend(fontsize=7.5,frameon=False,loc='upper left')
plt.tight_layout(); plt.savefig('docs/reports/final/fig_calibration.png',dpi=200)
