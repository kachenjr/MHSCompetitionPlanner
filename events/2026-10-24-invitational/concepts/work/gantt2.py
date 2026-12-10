import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
P=json.load(open('plan2.json'))
EARLY,LATE='#2a78d6','#eb6834'; INK,MUTED,GRID='#1f1f1d','#6b6a63','#e4e3de'
def lab(t):
    t=round(t); h=10+t//60; m=t%60; return f"{h if h<=12 else h-12}:{m:02d}"
panels=[('R1','N','Row 1 (Spectator Line 1) — north side',425),('R1','S','Row 1 (Spectator Line 1) — south side',423),
        ('R2','N','Row 2 (Spectator Line 2) — north side',445),('R2','S','Row 2 (Spectator Line 2) — south side',447)]
fig,axs=plt.subplots(4,1,figsize=(15,13),sharex=True,facecolor='#fcfcfb')
for ax,(row,side,title,cap) in zip(axs,panels):
    ax.set_facecolor('#fcfcfb')
    for b in [p for p in P if p['row']==row and p['side']==side]:
        c=EARLY if b['cls'] in('A','AA') else LATE
        x0,x1=b['arr'],b['dep']; y0,y1=b['a'],b['b']
        ax.add_patch(FancyBboxPatch((x0,y0+1.5),x1-x0,y1-y0-3,boxstyle='round,pad=0,rounding_size=3',fc=c,ec='#fcfcfb',lw=2))
        ax.text(x0+4,(y0+y1)/2,f"{b['band']}  {lab(x0)}–{lab(x1)}   ({b['b']-b['a']} ft)",va='center',ha='left',fontsize=9.5,color='white',fontweight='bold')
    if row=='R1':
        ax.axvspan(448,720,color='#1baf7a',alpha=0.10,lw=0); ax.text(470,cap*0.5,'open to spectators from ~5:28\n(~94 stalls for the evening session)',fontsize=10,color='#0f6b4a',va='center',fontweight='bold')
    for t in (390,645): ax.axvline(t,color=MUTED,lw=1,ls=(0,(4,3)))
    if row=='R2' and side=='S':
        ax.text(393,40,'A/AA awards 4:30',fontsize=9,color=MUTED); ax.text(648,40,'AAA+ awards 8:45',fontsize=9,color=MUTED)
    ax.set_ylim(cap+3,0); ax.set_xlim(20,720); ax.axhline(cap,color=INK,lw=1.2)
    ax.set_ylabel('ft from east end',color=MUTED,fontsize=9)
    ax.set_title(title,loc='left',fontsize=11.5,color=INK,fontweight='bold')
    ax.grid(axis='x',color=GRID,lw=0.8); ax.set_axisbelow(True)
    for s in ('top','right'): ax.spines[s].set_visible(False)
    for s in ('left','bottom'): ax.spines[s].set_color(GRID)
    ax.tick_params(colors=MUTED,labelsize=9)
ticks=list(range(30,721,60)); axs[-1].set_xticks(ticks); axs[-1].set_xticklabels([lab(t) for t in ticks])
fig.legend(handles=[plt.Rectangle((0,0),1,1,fc=EARLY),plt.Rectangle((0,0),1,1,fc=LATE)],labels=['Early show (A/AA) — trucks leave 5:15–5:26, 90 s apart','Late show (AAA/AAAA) — arrive 40 min before warm-up, leave after 8:45 awards'],loc='upper left',bbox_to_anchor=(0.005,0.962),ncol=2,frameon=False,fontsize=9.5)
fig.suptitle('Both rows: early bands on Row 1 (vehicles + 50 ft), late bands on Row 2 (vehicles + 65 ft); bays 20 ft wide',x=0.01,ha='left',fontsize=14,fontweight='bold',color=INK)
fig.text(0.01,0.005,'Bar height = bay length along the row (number in parentheses); bar width = time occupied. East end (top of each panel) exits first. Early arrival times from the current model.',fontsize=8.5,color=MUTED)
plt.tight_layout(rect=(0,0.015,1,0.94)); plt.savefig('/mnt/user-data/outputs/two_row_truck_timeline.png',dpi=115,facecolor=fig.get_facecolor())
