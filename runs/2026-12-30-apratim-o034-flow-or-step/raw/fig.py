import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from diff import D
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','text.color':'#0b0b0b','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
rows=[('Steps as chosen','split1'),('Every step in 2','split2'),('Every step in 4','split4'),('Every step in 8','split8')]
fig,ax=plt.subplots(5,1,figsize=(7.2,7.4),sharex=True,sharey=True,constrained_layout=True)
for a,(name,k) in zip(ax,rows):
    for b,c,l in (('base','#257de0','old first step, 1e-6 s'),('f8','#f47230','new first step, 2.3e-7 s')):
        d=np.loadtxt(f'{D}400/{b}-{k}.in'); a.plot(1e3*d[:,0],100*d[:,1],color=c,lw=1.6,label=l)
    a.set_title(name+', outlet as in the tutorial',loc='left',fontsize=9)
for f,c in (('own-base-split1','#257de0'),('own-f8','#f47230')):
    d=np.loadtxt(f'{D}400/{f}.in'); ax[4].plot(1e3*d[:,0],100*d[:,1],color=c,lw=1.6)
ax[4].set_title('Steps as chosen, incoming gas takes the state of its cell (test only)',loc='left',fontsize=9)
for a in ax: a.grid(axis='y',color='#e1e0d9',lw=.6); a.set_yticks([0,50,100]); a.set_xticks([1,5,10,15,20]); a.set_xlim(1,20); a.set_ylim(0,103)
h,l=ax[0].get_legend_handles_labels(); ax[4].legend(h,l,frameon=False,loc='upper right',fontsize=9); ax[4].set_xlabel('time [ms]'); fig.supylabel('share of the outlet where gas flows in [%]',fontsize=9,color='#52514e')
fig.savefig('inflow-400x160.png',dpi=150)
