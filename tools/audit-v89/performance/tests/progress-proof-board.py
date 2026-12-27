from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];old=json.loads((R/'deliverable/baseline-progress.json').read_text());new=json.loads((R/'deliverable/browser-smoke.json').read_text())
fig,axs=plt.subplots(1,2,figsize=(11.9,5.1),facecolor='#11181e');fig.subplots_adjust(left=.085,right=.97,bottom=.25,top=.75,wspace=.24)
for i,(a,o,n) in enumerate(zip(axs,old,new)):
 a.set_facecolor('#182128');a.set_ylim(-2,106);a.set_xlim(0,100)
 for source,name,color in [(o['state']['labels'],'V86','#ff936d'),(n['timeline'],'V89 candidate','#7cdcbd')]:
  times=[s['at'] for s in source];p=[float(str(s.get('pct','')).replace('%','') or 0) if 'pct'in s else s['percent'] for s in source];den=times[-1]-times[0];x=[100*(t-times[0])/den for t in times];a.step(x,p,where='post',color=color,lw=2.3,label=name);a.scatter(x[-1],p[-1],s=28,c=color,zorder=5)
 a.set_title(['Fafe · WRC','Open World'][i],loc='left',fontweight='bold',color='#f4f4eb',fontsize=14,pad=12);a.set_xlabel('Relative observed loading timeline (%)',color='#c7d0cf');a.grid(axis='y',alpha=.15,color='#b5c7c7');a.tick_params(colors='#cad3d3',labelsize=9);a.spines[['top','right']].set_visible(False);a.spines[['left','bottom']].set_color('#50606a');a.set_yticks([0,25,50,75,100]);a.axhline(100,color='#72858a',ls='--',lw=1)
 if i==0:a.set_ylabel('Displayed progress (%)',color='#c7d0cf');a.annotate('Old 100% while still loading\nthen jumps backwards',xy=(78,95),xytext=(32,60),color='#ffb49f',fontsize=10,arrowprops=dict(arrowstyle='->',color='#ff936d'))
 else:a.annotate('Actual terrain + lake phases,\nthen shader and cockpit setup',xy=(78,87),xytext=(18,61),color='#b4eedc',fontsize=10,arrowprops=dict(arrowstyle='->',color='#7cdcbd'))
fig.text(.032,.93,'RALLY WORLD  /  V89 LOADING FIX',color='#ffbf70',fontsize=11,fontweight='bold',fontfamily='monospace');fig.text(.032,.84,'Progress only reaches 100% when ready',fontsize=24,fontweight='bold',color='#f4f4eb');fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.055),ncol=2,frameon=False,labelcolor='#e7e8e3',fontsize=11);fig.text(.032,.02,'Real software-browser DOM samples; normalized independent timelines show monotonicity, not a controlled load-speed comparison.',color='#acbbc0',fontsize=10);fig.savefig(R/'deliverable/V89-progress-proof.jpg',dpi=150,facecolor=fig.get_facecolor())
