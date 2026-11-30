import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter, LogLocator, NullFormatter, NullLocator, LogFormatterMathtext, MultipleLocator

import argparse
parser = argparse.ArgumentParser(description="Regenerate the report figures from archived CSV records")
parser.add_argument('--results', type=Path, default=Path(__file__).resolve().parents[1]/'results')
parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parents[1]/'figures_regenerated')
args = parser.parse_args()
RES = args.results
P2 = RES/'presentation_ii'
REPORT_FIG = args.out
REPORT_FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.labelsize': 12,
    'axes.titlesize': 12,
    'legend.fontsize': 9,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'mathtext.fontset': 'cm',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.8,
    'axes.axisbelow': True,
    'pdf.fonttype': 42,
    'figure.dpi': 200,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.03,
})

FAMILY_LABEL = {
    'uniform': 'Uniform',
    'planted': 'Planted diagonal',
    'near_ties': 'Near ties',
    'equal': 'All equal',
    'adversarial': 'Adversarial blocks',
    'column_ramp': 'Column ramp',
}
FAMILY_COLOR = {
    'uniform': '#1f4e79',
    'planted': '#2e8b57',
    'near_ties': '#c17c00',
    'equal': '#7a3e9d',
    'adversarial': '#8b4513',
    'column_ramp': '#4f4f4f',
}
ALG_COLOR = {
    'hungarian': '#1f4e79',
    'greedy': '#c17c00',
    'exhaustive': '#8b1e3f',
    'original': '#1f4e79',
    'free_first': '#c17c00',
}
ALG_LABEL = {
    'hungarian': 'Hungarian',
    'greedy': 'Greedy',
    'exhaustive': 'Exhaustive',
    'original': 'Original',
    'free_first': 'Free-first',
}
MARKERS = ['o', 's', '^', 'D', 'v', 'P']


def apply_axis_style(ax, xlog=False, ylog=False, xticks=None, xticklabels=None):
    if xlog:
        ax.set_xscale('log', base=2)
    if ylog:
        ax.set_yscale('log')
    ax.grid(True, which='major', color='#d9d9d9', linewidth=0.6)
    ax.grid(False, which='minor')
    if xticks is not None:
        ax.set_xticks(xticks)
    if xticklabels is not None:
        ax.set_xticklabels(xticklabels)
    if xlog:
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_formatter(NullFormatter())
    if ylog:
        ax.yaxis.set_minor_formatter(NullFormatter())


def save(fig, name):
    pdf = REPORT_FIG/f'{name}.pdf'
    fig.savefig(pdf)
    plt.close(fig)


def medians_with_iqr(df, group_cols, value_col):
    q = df.groupby(group_cols)[value_col].quantile([0.25, 0.5, 0.75]).unstack()
    q.columns = ['q1', 'median', 'q3']
    return q.reset_index()


def plot_exhaustive():
    df = pd.read_csv(RES/'small.csv')
    inst = df.groupby(['rows','algorithm','seed','fingerprint'])['time_us'].median().reset_index()
    agg = medians_with_iqr(inst, ['rows','algorithm'], 'time_us')
    fig, ax = plt.subplots(figsize=(5.1, 3.6))
    for i, alg in enumerate(['hungarian','greedy','exhaustive']):
        sub = agg[agg.algorithm==alg].sort_values('rows')
        ax.plot(sub['rows'], sub['median'], marker=MARKERS[i], linewidth=1.8,
                markersize=4.5, color=ALG_COLOR[alg], label=ALG_LABEL[alg])
        ax.fill_between(sub['rows'], sub['q1'], sub['q3'], color=ALG_COLOR[alg], alpha=0.12)
    apply_axis_style(ax, ylog=True, xticks=sorted(agg.rows.unique()), xticklabels=[str(x) for x in sorted(agg.rows.unique())])
    ax.set_xlabel('Matrix dimension $n$')
    ax.set_ylabel(r'Median time per solve ($\mu$s)')
    ax.legend(frameon=False, loc='upper left')
    save(fig, 'exhaustive')


def plot_gaps():
    with plt.rc_context():
        d=pd.read_csv(RES/'full.csv'); d=d[d.algorithm=='greedy'].copy(); d['gap']=100*(d.cost-d.optimum)/d.optimum
        inst=d.groupby(['family','rows','seed','fingerprint']).gap.median(); s=inst.groupby(['family','rows']).quantile([.25,.5,.75]).unstack()
        plt.rcParams.update({'font.family':'serif','font.serif':['DejaVu Serif'],'mathtext.fontset':'cm','font.size':8.5,'axes.labelsize':9.5,'axes.linewidth':.7,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
        fig,ax=plt.subplots(figsize=(319.501/72,208.481/72)); fig.subplots_adjust(left=.155,right=.978,bottom=.17,top=.96)
        for fam,label,col,marker,ls in [('uniform','Uniform','#1f4e79','o','-'),('near_ties','Near ties','#bc7900','s','--'),('adversarial','Adversarial blocks','#8b4513','^','-.')]:
            t=s.loc[fam].sort_index(); x=t.index.to_numpy(); lo,med,hi=(t[k].to_numpy() for k in [.25,.5,.75]); assert min(lo)>0
            ax.fill_between(x,lo,hi,color=col,alpha=.13,linewidth=0)
            ax.plot(x,med,color=col,marker=marker,ms=3.5,lw=1.15,ls=ls,label=label)
        ax.set_xscale('log',base=2); ax.set_yscale('log'); xs=[16,32,64,128,256,512,1024]; ax.set_xticks(xs,[str(n) for n in xs]); ax.xaxis.set_minor_locator(NullLocator()); ax.yaxis.set_major_locator(LogLocator(base=10,numticks=10)); ax.yaxis.set_major_formatter(LogFormatterMathtext()); ax.yaxis.set_minor_locator(NullLocator()); ax.set_ylim(1e-3,6e4); ax.set_xlim(13.8,1180); ax.grid(axis='y',which='major',color='#d8d8d8',linewidth=.45); ax.set_axisbelow(True); ax.set_xlabel(r'Matrix dimension $n$',labelpad=4); ax.set_ylabel('Greedy excess cost (%)',labelpad=5); ax.legend(loc='center right',bbox_to_anchor=(.99,.51),frameon=False,handlelength=1.7,borderaxespad=.3,labelspacing=.45); plt.rcParams['savefig.bbox'] = None
        fig.savefig(REPORT_FIG/'gaps.pdf'); plt.close(fig)


def plot_operations():
    df = pd.read_csv(RES/'full.csv')
    h = df[df.algorithm=='hungarian']
    inst = h.groupby(['family','rows','seed','fingerprint'])['scans'].median().reset_index()
    agg = medians_with_iqr(inst, ['family','rows'], 'scans')
    order = ['uniform','planted','near_ties','equal','adversarial']
    fig, ax = plt.subplots(figsize=(4.9, 3.25))
    for i, fam in enumerate(order):
        sub = agg[agg.family==fam].sort_values('rows')
        ax.plot(sub['rows'], sub['median'], marker=MARKERS[i%len(MARKERS)], linewidth=1.8,
                markersize=4.5, color=FAMILY_COLOR[fam], label=FAMILY_LABEL[fam])
        if fam in ['uniform','near_ties']:
            ax.fill_between(sub['rows'], sub['q1'], sub['q3'], color=FAMILY_COLOR[fam], alpha=0.12)
    xs = sorted(agg.rows.unique())
    apply_axis_style(ax, xlog=True, ylog=True, xticks=xs, xticklabels=[str(x) for x in xs])
    ax.set_xlabel('Matrix dimension $n$')
    ax.set_ylabel('Reduced-cost inspections')
    ax.legend(frameon=False, loc='upper left', ncol=1)
    save(fig, 'operations')


def plot_runtime():
    df = pd.read_csv(RES/'full.csv')
    inst = df.groupby(['family','rows','algorithm','seed','fingerprint'])['time_us'].median().reset_index()
    agg = medians_with_iqr(inst, ['family','rows','algorithm'], 'time_us')
    order = ['uniform','planted','near_ties','equal','adversarial']
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.0), sharey=True)
    for ax, alg in zip(axes, ['hungarian','greedy']):
        for i, fam in enumerate(order):
            sub = agg[(agg.algorithm==alg)&(agg.family==fam)].sort_values('rows')
            ax.plot(sub['rows'], sub['median']/1000.0, marker=MARKERS[i], linewidth=1.8,
                    markersize=4.2, color=FAMILY_COLOR[fam], label=FAMILY_LABEL[fam])
            if fam in ['uniform','near_ties']:
                ax.fill_between(sub['rows'], sub['q1']/1000.0, sub['q3']/1000.0,
                                color=FAMILY_COLOR[fam], alpha=0.10)
        xs = sorted(agg.rows.unique())
        apply_axis_style(ax, xlog=True, ylog=True, xticks=xs, xticklabels=[str(x) for x in xs])
        ax.set_title(ALG_LABEL[alg])
        ax.set_xlabel('Matrix dimension $n$')
    axes[0].set_ylabel('Median time per solve (ms)')
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc='lower center', ncol=3, bbox_to_anchor=(.5,-.04))
    fig.subplots_adjust(bottom=.25,wspace=.16)
    save(fig, 'runtime')


def plot_memory():
    df = pd.read_csv(RES/'memory.csv')
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4))
    for alg in ['hungarian','greedy']:
        sub = df[df.algorithm==alg].sort_values('n')
        axes[0].plot(sub['n'], sub['workspace_bytes']/1024.0, marker='o' if alg=='hungarian' else 's',
                     linewidth=1.8, markersize=4.5, color=ALG_COLOR[alg], label=ALG_LABEL[alg])
        axes[1].plot(sub['n'], sub['peak_rss_kib']/1024.0, marker='o' if alg=='hungarian' else 's',
                     linewidth=1.8, markersize=4.5, color=ALG_COLOR[alg], label=ALG_LABEL[alg])
    xs = sorted(df.n.unique())
    for ax in axes:
        apply_axis_style(ax, xlog=True, ylog=False, xticks=xs, xticklabels=[str(x) for x in xs])
        ax.set_xlabel('Matrix dimension $n$')
    axes[0].set_title('Workspace excluding the input')
    axes[0].set_ylabel('Owned vector capacities (KiB)')
    axes[0].set_yscale('log')
    axes[0].yaxis.set_minor_formatter(NullFormatter())
    axes[1].set_title('Observed process high-water mark')
    axes[1].set_ylabel('Process peak resident size (MiB)')
    axes[1].legend(frameon=False, loc='upper left')
    save(fig, 'memory')


def plot_kitti_sequences():
    df = pd.read_csv(RES/'kitti_per_sequence.csv')
    p = df.pivot_table(index=['sequence'], columns=['metric','method'], values='recall_pct')
    seqs = sorted(p.index.tolist())
    dist = []
    iou = []
    labels = []
    seqs=list(range(21))
    for s in seqs:
        if s == 17:
            labels.append(f'{s:04d}')
            dist.append(np.nan); iou.append(np.nan)
            continue
        labels.append(f'{s:04d}')
        dist.append(p.loc[s, ('distance','hungarian')] - p.loc[s, ('distance','greedy')])
        iou.append(p.loc[s, ('iou','hungarian')] - p.loc[s, ('iou','greedy')])
    x = np.arange(len(labels))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8.1, 3.5))
    ax.bar(x-w/2, dist, width=w, color=FAMILY_COLOR['uniform'], label='Distance')
    ax.bar(x+w/2, iou, width=w, color='#b04a8d', label='IoU')
    ax.axhline(0, color='black', linewidth=0.8)
    ax.grid(True, axis='y', color='#d9d9d9', linewidth=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=90)
    ax.set_xlabel('KITTI training sequence (0017 has no Car boxes)')
    ax.set_ylabel('Recall difference H -- G (pp)')
    ax.legend(frameon=False, loc='upper right')
    save(fig, 'kitti_sequences')


def plot_kitti_association():
    with plt.rc_context():
        plt.rcParams.update({'font.family':'serif','font.size':10,'axes.labelsize':11,'legend.fontsize':9,'xtick.labelsize':10,'ytick.labelsize':10,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.8,'axes.axisbelow':True,'pdf.fonttype':42})
        a=pd.read_csv(RES/'kitti_aggregate.csv')
        s=pd.read_csv(RES/'kitti_subgroups.csv').query("property == 'occlusion'").copy(); s['group']=s['group'].astype(int)
        fig, (left,right)=plt.subplots(1,2,figsize=(8,3.1))
        colors={'hungarian':'#1f4e79','greedy':'#c17c00'}
        for i,m in enumerate(colors):
            vals=[int(a.loc[(a.method==m)&(a.metric==k),'incorrect'].iloc[0]) for k in ['distance','iou']]
            left.bar(np.arange(2)+(i-.5)*.34,vals,width=.34,color=colors[m],label=m.capitalize())
        left.set_xticks([0,1],['Center distance','IoU'])
        left.set_ylabel('Incorrect real associations')
        left.set_ylim(0,530)
        left.yaxis.set_major_locator(MultipleLocator(100))
        left.grid(axis='y',color='#d9d9d9',lw=.6)
        left.legend(loc='upper right',frameon=False)
        for m in colors:
            for metric in ['distance','iou']:
                sub=s[(s.method==m)&(s.metric==metric)].sort_values('group')
                right.plot(sub.group,100-sub.recall_pct,marker='o' if metric=='distance' else 's',linestyle='-' if metric=='distance' else '--',color=colors[m],lw=1.8,ms=4.5,label=('H' if m=='hungarian' else 'G')+' / '+('distance' if metric=='distance' else 'IoU'))
        right.set_xlabel('Current annotation occlusion code',fontsize=10.5,labelpad=6)
        right.set_ylabel('Continuation miss rate (%)')
        right.set_xticks([0,1,2,3]);right.set_xlim(-.18,3.18);right.set_ylim(0,6.15)
        right.yaxis.set_major_locator(MultipleLocator(1))
        right.grid(axis='both',color='#d9d9d9',lw=.6)
        right.legend(loc='upper left',ncol=2,frameon=False,fontsize=8,columnspacing=1.1)
        fig.subplots_adjust(left=.105,right=.975,bottom=.19,top=.94,wspace=.42)
        fig.canvas.draw()
        r=fig.canvas.get_renderer()
        for ax in [left,right]:
            for t in [ax.xaxis.label,ax.yaxis.label]:
                b=t.get_window_extent(r); assert b.x0>=0 and b.x1<=fig.bbox.x1 and b.y0>=0 and b.y1<=fig.bbox.y1,(t.get_text(),b)
        fig.savefig(REPORT_FIG/'kitti_association.pdf',bbox_inches='tight',pad_inches=.12)
        plt.close(fig)


def plot_optimization_runtime():
    df = pd.read_csv(P2/'square_summary.csv')
    # ensure labels match
    df['family'] = df['family'].replace({'column_ramp':'column_ramp'})
    families = ['uniform','planted','near_ties','equal','adversarial','column_ramp']
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.0), sharey=True)
    for ax, alg in zip(axes, ['original','free_first']):
        for i, fam in enumerate(families):
            sub = df[(df.algorithm==alg)&(df.family==fam)].sort_values('n')
            ax.plot(sub['n'], sub['time_us']/1000.0, marker=MARKERS[i], linewidth=1.8,
                    markersize=4.2, color=FAMILY_COLOR[fam], label=FAMILY_LABEL[fam])
        xs = sorted(df.n.unique())
        apply_axis_style(ax, xlog=True, ylog=True, xticks=xs, xticklabels=[str(x) for x in xs])
        ax.set_title(ALG_LABEL[alg])
        ax.set_xlabel('Matrix dimension $n$')
    axes[0].set_ylabel('Median time per solve (ms)')
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc='lower center', ncol=3, bbox_to_anchor=(.5,-.04), fontsize=9)
    fig.subplots_adjust(bottom=.25,wspace=.16)
    save(fig, 'optimization_runtime')


def plot_optimization_operations():
    df = pd.read_csv(P2/'square_summary.csv')
    # Build grouped curves: one cubic trace (three coincident series) and one quadratic trace.
    cubic_specs = [('equal','original'), ('column_ramp','original'), ('column_ramp','free_first')]
    quad_spec = ('equal','free_first')
    # use equal/original values as representative cubic trace
    for fam,alg in cubic_specs[1:]:
        a=df[(df.family==fam)&(df.algorithm==alg)].sort_values('n').scans.to_numpy()
        b=df[(df.family=='equal')&(df.algorithm=='original')].sort_values('n').scans.to_numpy()
        assert np.array_equal(a,b)
    cubic = df[(df.family==cubic_specs[0][0]) & (df.algorithm==cubic_specs[0][1])].sort_values('n')
    quad = df[(df.family==quad_spec[0]) & (df.algorithm==quad_spec[1])].sort_values('n')
    fig, ax = plt.subplots(figsize=(4.8, 3.1))
    ax.plot(cubic['n'], cubic['scans'], marker='o', linewidth=1.9, markersize=4.6,
            color='#7a3e9d', label=r'Cubic cases, $\Theta(n^3)$')
    ax.plot(quad['n'], quad['scans'], marker='s', linewidth=1.9, markersize=4.6,
            color='#c17c00', label=r'All equal, free-first: $\Theta(n^2)$')
    xs = sorted(df.n.unique())
    apply_axis_style(ax, xlog=True, ylog=True, xticks=xs, xticklabels=[str(x) for x in xs])
    ax.set_xlabel('Matrix dimension $n$')
    ax.set_ylabel('Reduced-cost inspections')
    ax.legend(frameon=False, loc='upper left', fontsize=9)
    save(fig, 'optimization_operations')

if __name__ == '__main__':
    plot_exhaustive()
    plot_gaps()
    plot_operations()
    plot_runtime()
    plot_memory()
    plot_kitti_sequences()
    plot_kitti_association()
    plot_optimization_runtime()
    plot_optimization_operations()
    print('All figures regenerated.')
