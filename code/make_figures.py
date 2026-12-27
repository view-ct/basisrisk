"""Plan P08: three figures for REPORT.md, drawn only from result files (no loss table is read). From the repository root."""
import io,re,pathlib,numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=pathlib.Path(__file__).parents[1]/'results'
BLUE,ORANGE='#2a78d6','#eb6834'
STYLE={'I2':(BLUE,'o','I2 (driest 30 days)'),'I5':(ORANGE,'s','I5 (October dry run)')}

def rho_table():
    """'rho by unit' of heldout_rehearsal.txt (training provinces only)."""
    s=(R/'heldout_rehearsal.txt').read_text(encoding='utf8')
    assert s.startswith('REHEARSAL: nine training provinces')
    rows=re.findall(r'^([A-Z][A-Za-z ]+?)\s+(-?\d\.\d{3})\s+(-?\d\.\d{3})\s*$',s.split('rho by unit')[1].split('mean rho')[0],re.M)
    assert len(rows)==9
    return pd.DataFrame([(float(a),float(b)) for _,a,b in rows],index=[n for n,_,_ in rows],columns=['I2','I5'])

def group_table():
    """group -> (province-years, mean loss percent) from wet_dry.txt."""
    s=(R/'wet_dry.txt').read_text(encoding='utf8')
    out={}
    for g in ('dry only','wet only','both','neither'):
        n,mean=re.search(r'^%s\s+(\d+)\s+(\d+\.\d+)'%g,s,re.M).groups(); out[g]=(int(n),float(mean))
    return out

def premium_table():
    """(index, case) -> premium minus case A, one value per province, leave-one-year-out terms."""
    T=pd.read_csv(R/'contract_training.csv'); T=T[T.terms=='loyo']; out={}
    for k in ('I1','I2'):
        P=T[T['index']==k].pivot(index='province',columns='case',values='premium')
        for c in 'BCD': out[k,c]=(P[c]-P['A']).to_numpy()
    return out

def clean(ax):
    ax.spines[['top','right']].set_visible(False); ax.grid(axis='y',color='#e4e4e4',lw=.6); ax.set_axisbelow(True)

def save(fig,name):
    fig.savefig(R/name,dpi=150,facecolor='white'); plt.close(fig)

def fig1():
    T=rho_table(); n=len(T); fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained'); clean(ax)
    for dx,k in ((-.13,'I2'),(.13,'I5')):
        c,m,label=STYLE[k]
        ax.plot(np.arange(n)+dx,T[k],m,color=c,ms=7,label=label)
        ax.plot(n+.4+dx,T[k].mean(),'D',color=c,ms=9,mec='black')
    ax.axhline(0,color='black',lw=.8); ax.axvline(n-.3,color='#999999',lw=.8,ls=':')
    ax.set_xticks(list(range(n))+[n+.4],list(T.index)+['Mean'],rotation=45,ha='right')
    ax.set_ylabel('Spearman correlation with loss'); ax.set_ylim(-.5,.1); ax.legend(frameon=False,loc='lower left')
    save(fig,'fig1_rho.png')

def fig2():
    G=group_table(); fig,ax=plt.subplots(figsize=(6.5,4),layout='constrained'); clean(ax)
    bars=ax.bar(range(len(G)),[m for _,m in G.values()],color=BLUE,width=.6)
    ax.bar_label(bars,labels=[f'n = {n}' for n,_ in G.values()],padding=3)
    ax.set_xticks(range(len(G)),['Dry only','Wet only','Both','Neither'])
    ax.set_ylabel('Mean loss (%)'); ax.set_ylim(0,12)
    save(fig,'fig2_groups.png')

def fig3():
    D=premium_table(); fig,axes=plt.subplots(1,2,figsize=(8,4),sharey=True,layout='constrained')
    for ax,k,title in zip(axes,('I1','I2'),('I1 (total rain)','I2 (driest 30 days)')):
        clean(ax); ax.axhline(0,color='black',lw=.8)
        for i,c in enumerate('BCD'):
            ax.plot(i+np.linspace(-.18,.18,9),D[k,c],'o',color=BLUE,ms=6)
        ax.set_xticks(range(3),['B\nPOWER,\nown terms','C\nPOWER,\nCHIRPS terms','D\nPOWER scaled,\nCHIRPS terms'])
        ax.set_xlim(-.5,2.5); ax.set_xlabel(title)
    axes[0].set_ylabel('Premium minus case A (share of sum insured)')
    save(fig,'fig3_premium.png')

if __name__=='__main__':
    fig1(); fig2(); fig3()
    print(rho_table().to_string()); print(group_table())
    for k,v in premium_table().items(): print(k,np.round(v,4).tolist())
