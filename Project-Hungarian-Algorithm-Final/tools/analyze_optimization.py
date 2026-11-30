"""Aggregate paired final experiments and regenerate vector figures."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=Path('results/presentation_ii'));a=p.parse_args();d=a.results
s=pd.read_csv(d/'square.csv',dtype={'fingerprint':str});k=pd.read_csv(d/'kitti.csv',dtype={'sequence':str,'fingerprint':str})
keys=['family','n','seed'];assert len(s)==756 and s.groupby(keys+['algorithm']).size().eq(3).all()
assert s.groupby(keys).cost.nunique().eq(1).all() and s.groupby(keys).fingerprint.nunique().eq(1).all()
q=s.groupby(keys+['algorithm'],as_index=False).agg(time_us=('time_us','median'),scans=('scans','first'),expansions=('expansions','first'),cost=('cost','first'))
q.to_csv(d/'square_instance_medians.csv',index=False)
a=q.groupby(['family','n','algorithm'],as_index=False).agg(time_us=('time_us','median'),scans=('scans','median'),expansions=('expansions','median'))
a.to_csv(d/'square_summary.csv',index=False)
wide=a.pivot(index=['family','n'],columns='algorithm',values=['time_us','scans']);wide.columns=['_'.join(x) for x in wide.columns];wide['speedup']=wide.time_us_original/wide.time_us_free_first;wide['scan_ratio']=wide.scans_original/wide.scans_free_first;wide.to_csv(d/'square_comparison.csv')
fits=[]
for (fam,alg),g in a[a.n>=64].groupby(['family','algorithm']):
 for field in ['time_us','scans']:
  x=np.log(g.n);y=np.log(g[field]);b,c=np.polyfit(x,y,1);fits.append((fam,alg,field,b,1-((y-b*x-c)**2).sum()/((y-y.mean())**2).sum()))
pd.DataFrame(fits,columns=['family','algorithm','measure','slope','r2']).to_csv(d/'scaling_fits.csv',index=False)
kk=['sequence','frame','metric'];assert len(k)==31948 and k.groupby(kk).size().eq(2).all();assert k.groupby(kk).objective.nunique().eq(1).all() and k.groupby(kk).fingerprint.nunique().eq(1).all()
z=k.groupby(['metric','method']).agg(pairs=('frame','size'),eligible=('eligible','sum'),predicted=('predicted','sum'),correct=('correct','sum'),objective=('objective','sum'),scans=('scans','sum'),expansions=('expansions','sum'),peak_workspace=('workspace_bytes','max'),same_real_links=('same_real_links','sum'));z['precision_pct']=100*z.correct/z.predicted;z['recall_pct']=100*z.correct/z.eligible;z['median_active_us']=k[k.previous+k.current>0].groupby(['metric','method']).time_us.median();z.to_csv(d/'kitti_summary.csv')
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
colors={'uniform':'#0072B2','planted':'#009E73','near_ties':'#D55E00','equal':'#CC79A7','adversarial':'#E69F00','column_ramp':'#4B5563'}
labels={'uniform':'Uniform','planted':'Planted','near_ties':'Near ties','equal':'All equal','adversarial':'Adversarial','column_ramp':'Column ramp'}
fig,axs=plt.subplots(1,2,figsize=(7.2,2.65),sharey=True)
for ax,alg,title in zip(axs,['original','free_first'],['Original','Free-first']):
 for fam,g in a[a.algorithm==alg].groupby('family'):
  ax.loglog(g.n,g.time_us/1000,marker='o',ms=3,lw=1.25,color=colors[fam],label=labels[fam]);
 ax.set(title=title,xlabel='Matrix dimension n');ax.grid(alpha=.2,which='both')
axs[0].set_ylabel('Median time (ms)');handles,labs=axs[1].get_legend_handles_labels();fig.legend(handles,labs,loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,-.01),fontsize=8);fig.tight_layout(rect=(0,.16,1,1));fig.savefig(d/'optimization_runtime.pdf',bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(3.5,2.7))
for fam,ls in [('equal','-'),('column_ramp','--')]:
 for alg,m in [('original','o'),('free_first','s')]:
  g=a[(a.family==fam)&(a.algorithm==alg)];ax.loglog(g.n,g.scans,ls=ls,marker=m,ms=3,lw=1.2,label=labels[fam]+' / '+('O' if alg=='original' else 'F'),color='#0072B2' if alg=='original' else '#D55E00')
ax.set(xlabel='Matrix dimension n',ylabel='Reduced-cost inspections');ax.grid(alpha=.2,which='both');ax.legend(fontsize=7,frameon=False);fig.tight_layout();fig.savefig(d/'optimization_operations.pdf');plt.close(fig)
print(wide.xs(1024,level='n').to_string());print(z.to_string())
