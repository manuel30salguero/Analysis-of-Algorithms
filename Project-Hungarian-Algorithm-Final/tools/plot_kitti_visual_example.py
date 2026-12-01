"""Render actual KITTI annotation geometry and C++ associations (no RGB images)."""
import csv, pathlib, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
root=pathlib.Path(__file__).resolve().parents[1]
rows=list(csv.DictReader(open(root/'results/kitti_visual_example.csv')))
boxes={f:[r for r in rows if r['kind']=='box' and int(r['frame'])==f] for f in (374,375)}
colors={83:'#1976a3',88:'#a96a00',86:'#267a57',84:'#777777'}
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','pdf.fonttype':42})
fig,axs=plt.subplots(2,2,figsize=(8.4,4.5),gridspec_kw={'height_ratios':[1,1.25]})
for ax,(f,bs) in zip(axs[0],boxes.items()):
    ax.set_title(f'Frame {f}: annotated boxes',fontsize=11,fontweight='bold')
    for r in bs:
        x,y,w,h=map(float,[r['cx'],r['cy'],r['w'],r['h']]); ident=int(r['id']); c=colors[ident]
        ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fill=False,edgecolor=c,lw=1.7,linestyle='--' if ident==83 else '-'))
        ax.plot(x,y,'o',color=c,ms=3)
        # Place labels apart for the overlapping pair.
        dx={83:45,88:-60,86:10,84:0}[ident]; dy={83:-42,88:48,86:-30,84:-15}[ident]
        ax.annotate(f'ID {ident}',(x,y),(x+dx,y+dy),fontsize=8,color=c,ha='center',arrowprops=dict(arrowstyle='-',lw=.7,color=c))
    ax.set_xlim(-25,790);ax.set_ylim(390,125);ax.set_aspect('equal');ax.set_xlabel('Image x (pixels)',fontsize=8);ax.set_ylabel('y (px)',fontsize=8);ax.tick_params(labelsize=8);ax.spines[['top','right']].set_visible(False)
for ax,method,title,cost in zip(axs[1],['hungarian','greedy'],['Hungarian: 1 / 3 correct','Greedy: 3 / 3 correct'],[892167,1055266]):
    ax.set_title(title,fontsize=11,fontweight='bold'); ax.set_xlim(-.25,1.25);ax.set_ylim(-.45,3.85);ax.axis('off')
    ys={374:{i:3-i for i in range(4)},375:{i:2.5-i for i in range(3)}}
    ax.text(0,3.65,'Frame 374',ha='center',fontsize=9);ax.text(1,3.65,'Frame 375',ha='center',fontsize=9)
    for r in rows:
        if r['kind']!=method:continue
        i,j=int(r['idx']),int(r['target']); yy=ys[374][i]
        if j<0:
            ax.text(.15,yy,'unmatched',va='center',color='#666666',fontsize=8);continue
        good=int(r['correct']); ax.plot([.12,.88],[yy,ys[375][j]],color='#267a57' if good else '#b23c32',lw=1.8,ls='-' if good else '--',zorder=1)
    for f,x in [(374,0),(375,1)]:
        for i,r in enumerate(boxes[f]):
            ax.text(x,ys[f][i],f"ID {r['id']}",ha='center',va='center',fontsize=9,color=colors[int(r['id'])],bbox=dict(boxstyle='round,pad=.22',fc='white',ec=colors[int(r['id'])],lw=.8),zorder=2)
    ax.text(.5,-.32,f'Objective: {cost:,}',ha='center',fontsize=10,fontweight='bold')
fig.text(.5,.015,'Solid green: correct link   |   Dashed red: identity mismatch',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.05,1,1),pad=.8,h_pad=.6)
out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root/'figures/kitti_visual_example.pdf'
fig.savefig(out,bbox_inches='tight',pad_inches=.05)
# Compact report version: use the same computed links in a categorical diagram.
fig2,aa=plt.subplots(2,1,figsize=(3.38,2.43))
for ax,method,title,cost in zip(aa,['hungarian','greedy'],['Hungarian: 1/3 correct','Greedy: 3/3 correct'],[892167,1055266]):
    ax.set_xlim(-.12,1.12);ax.set_ylim(-.3,3.45);ax.axis('off')
    ax.set_title(f'{title}  |  Cost {cost:,}',fontsize=8.1,fontweight='bold',pad=1)
    ys={374:{i:3-i for i in range(4)},375:{i:2.5-i for i in range(3)}}
    for r in rows:
        if r['kind']!=method:continue
        i,j=int(r['idx']),int(r['target']);yy=ys[374][i]
        if j<0:ax.text(.15,yy,'unmatched',va='center',color='#666666',fontsize=7);continue
        good=int(r['correct']);ax.plot([.08,.92],[yy,ys[375][j]],color='#267a57' if good else '#b23c32',lw=1.25,ls='-' if good else '--')
    for f,x in [(374,0),(375,1)]:
        for i,r in enumerate(boxes[f]):ax.text(x,ys[f][i],r['id'],ha='center',va='center',fontsize=7.5,color=colors[int(r['id'])],bbox=dict(boxstyle='round,pad=.14',fc='white',ec=colors[int(r['id'])],lw=.6))
fig2.text(.12,.975,'Frame 374',ha='center',fontsize=7.5);fig2.text(.88,.975,'Frame 375',ha='center',fontsize=7.5)
fig2.text(.5,.016,'Solid: correct  |  Dashed: mismatch',ha='center',fontsize=7.5)
fig2.tight_layout(rect=(0,.045,1,.92),pad=.25,h_pad=.6)
fig2.savefig(out.with_name('kitti_visual_compact.pdf'),bbox_inches='tight',pad_inches=.035)

# IEEE report version: annotation geometry and links in one column.
plt.close(fig)
plt.close(fig2)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7,'pdf.fonttype':42})
fig=plt.figure(figsize=(3.45,2.62))
for k,(f,bs) in enumerate(boxes.items()):
 ax=fig.add_axes([.095+k*.46,.725,.405,.225]);ax.set_title(f'Frame {f}',fontsize=8,fontweight='bold',pad=1.8)
 for r in bs:
  x,y,w,h=map(float,[r['cx'],r['cy'],r['w'],r['h']]); ident=int(r['id']); c=colors[ident]
  ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fill=False,edgecolor=c,lw=.9,linestyle='--' if ident==83 else '-'))
  ax.plot(x,y,'o',color=c,ms=1.7)
  tx,ty={83:(460,136),88:(440,301),86:(700,136),84:(180,290)}[ident]
  ax.annotate(str(ident),(x,y),(tx,ty),fontsize=6.3,color=c,ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=.5,color=c,shrinkA=1,shrinkB=1))
 ax.set_xlim(-25,820);ax.set_ylim(385,110);ax.set_aspect('equal',adjustable='box');ax.set_yticks([200,350]);ax.set_xticks([0,400,800]);ax.tick_params(labelsize=5.7,length=2,pad=1);ax.spines[['top','right']].set_visible(False)
 if k==0:ax.set_ylabel('y (px)',fontsize=5.7,labelpad=0)
 else:ax.set_yticklabels([])
fig.text(.53,.665,'Image x (px)   |   Original box geometry',ha='center',fontsize=6.4)
for k,(method,title,cost) in enumerate(zip(['hungarian','greedy'],['Hungarian: 1/3 correct','Greedy: 3/3 correct'],[892167,1055266])):
 ax=fig.add_axes([.055,.365-k*.29,.89,.23]);ax.set_xlim(-.12,1.12);ax.set_ylim(-.24,3.3);ax.axis('off')
 ax.set_title(f'{title}  |  Cost {cost:,}',fontsize=7.6,fontweight='bold',pad=2.5)
 ys={374:{i:3-i for i in range(4)},375:{i:2.5-i for i in range(3)}}
 for r in rows:
  if r['kind']!=method:continue
  i,j=int(r['idx']),int(r['target']);yy=ys[374][i]
  if j<0:ax.text(.13,yy,'unmatched',va='center',color='#666666',fontsize=6.5);continue
  good=int(r['correct']);ax.plot([.08,.92],[yy,ys[375][j]],color='#267a57' if good else '#b23c32',lw=1.1,ls='-' if good else '--')
 for f,x in [(374,0),(375,1)]:
  for i,r in enumerate(boxes[f]):ax.text(x,ys[f][i],r['id'],ha='center',va='center',fontsize=6.5,color=colors[int(r['id'])],bbox=dict(boxstyle='round,pad=.11',fc='white',ec=colors[int(r['id'])],lw=.55))
fig.text(.5,.012,'Left: frame 374   |   Right: frame 375\nSolid: correct   |   Dashed: mismatch',ha='center',va='bottom',fontsize=6.4)
fig.savefig(out.with_name('kitti_visual_report.pdf'))
plt.close(fig)
