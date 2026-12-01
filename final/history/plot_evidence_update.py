from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent
m=json.loads((R/'summary.json').read_text());s=json.loads((R/'supplement_summary.json').read_text())
a=[m['external_all_compatible'],m['external_some_only'],m['external_none']]
b=[s['tether_48h_all'],s['tether_48h_some_only'],s['tether_48h_none']]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig,ax=plt.subplots(figsize=(12,6.1),facecolor='white');fig.subplots_adjust(left=.245,right=.93,top=.74,bottom=.18)
y=np.array([2.4,1.2,0.])
ax.barh(y+.17,a,height=.25,color='#AEBBC7',label='One-week window',zorder=3)
ax.barh(y-.17,b,height=.25,color='#24668B',label='48-hour window',zorder=3)
for yy,va,vb in zip(y,a,b):
 ax.text(va+2.6,yy+.17,str(va),va='center',color='#526372',fontsize=13)
 ax.text(vb+2.6,yy-.17,str(vb),va='center',color='#16496A',fontsize=13,fontweight='bold')
ax.set_yticks(y,['Compatible in all\ntested variants','Compatible in some\nvariants only','Compatible in no\ntested variant']);ax.tick_params(axis='y',length=0,pad=18,labelsize=12)
ax.set_xlim(0,190);ax.set_xticks([0,50,100,150]);ax.tick_params(axis='x',length=0,pad=10,labelcolor='#6C7A86',labelsize=10);ax.xaxis.grid(True,color='#E9EDF0',linewidth=.9,zorder=0);ax.set_axisbelow(True)
ax.set_ylim(-.6,3);ax.set_xlabel('Number of parameter sets',fontsize=10,color='#6C7A86',labelpad=9)
fig.text(.055,.935,'Fewer compatible sets under a 48-hour constraint',fontsize=19,fontweight='bold',color='#182D3C')
fig.text(.055,.878,'The same 189 USDC-retained parameter sets, checked against two Tether payment windows.',fontsize=11.2,color='#5C6E7C')
ax.legend(loc='lower left',bbox_to_anchor=(0,1.015),ncol=2,frameon=False,fontsize=11,handlelength=1.2,columnspacing=2,borderaxespad=0)
fig.text(.055,.045,'Counts describe model compatibility, not event probabilities. The payment windows may overlap.',fontsize=9.4,color='#70808C')
for ext in ['png','svg','pdf']:fig.savefig(R/'figures'/f'evidence_update.{ext}',dpi=220,facecolor='white')
for item in fig.texts:item.set_visible(False)
fig.set_size_inches(12,4.5)
fig.subplots_adjust(left=.245,right=.93,top=.83,bottom=.15)
fig.savefig(R/'figures/evidence_update_slide.png',dpi=220,facecolor='white')
plt.close(fig)
print(R/'figures/evidence_update.png')
