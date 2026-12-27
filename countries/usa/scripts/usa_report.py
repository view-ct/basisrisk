"""Checks and traps behind the README, OPEN states only: no loss of a held-back state is read into any number here.
Run: python countries/usa/scripts/usa_report.py FOLDER_WITH_ZIPS"""
import sys
import pandas as pd
from usa_loss import KEY,groups,kept_back,load,tidy
YIELD=['90','01']; REVENUE=['25','42','44','45','02','03']            # farm-level yield plans; farm-level revenue plans
FARM=YIELD+REVENUE+['96']
PREVENTED='NP P PP PT P1 P2 P3 P4 PF PU H3 U3'.split()

def cost(col,sob,by,cause):
    return 100*col[col.group==cause].groupby(by).indemnity.sum().reindex(sob.groupby(by).size().index,fill_value=0)/sob.groupby(by).liability.sum()

if __name__=='__main__':
    held=kept_back(); col,sob=(d[~d.region_code.isin(held)] for d in load(sys.argv[1]))
    col=col.assign(group=col.cause.map(groups())); show=lambda title,t:print(f'\n{title}\n{t.to_string()}')
    print('Open states only')
    a=col.groupby(KEY)[['indemnity','liability','pol_ind']].sum(); b=sob.groupby(KEY)[['indemnity','liability','pol_ind']].sum()
    j=b.join(a,rsuffix='_col').fillna(0); d=j.indemnity_col-j.indemnity
    print('state-crop-years',len(j),'; indemnity differs by more than $1,000 in',(d.abs()>1000).sum()); print(j[d.abs()>1000].to_string())
    print('claims-file liability above total liability in',(j.liability_col>j.liability*1.0001).sum(),'; rows with an indemnified policy',round((col.pol_ind>0).mean(),4))
    y=j.groupby('year').sum()
    show('Claims file as a share of all business, by year',pd.DataFrame({'liability':y.liability_col/y.liability,'policies_indemnified':y.pol_ind_col/y.pol_ind}).round(2).T)
    dr=pd.DataFrame({'right':100*col[col.group=='drought'].groupby('year').indemnity.sum()/y.liability,'wrong':100*col[col.group=='drought'].groupby('year').indemnity.sum()/col.groupby('year').liability.sum(),'wrong_drought_rows':100*col[col.group=='drought'].groupby('year').indemnity.sum()/col[col.group=='drought'].groupby('year').liability.sum()})
    show('Drought loss cost %, right and wrong denominators',dr.round(1).T)
    g=col.pivot_table(index='crop',columns='group',values='indemnity',aggfunc='sum'); show('Share of indemnity by group, 1989-2025 %',(100*g.div(g.sum(axis=1),axis=0)).round(1).T)
    late=col[col.year>=2011]; g=late.pivot_table(index='year',columns='group',values='indemnity',aggfunc='sum').fillna(0); show('Share of indemnity by group and year, from 2011 %',(100*g.div(g.sum(axis=1),axis=0)).round(1).T)
    c,s=(d[(d.crop=='corn')] for d in (col,sob))
    show('Corn drought loss cost % by plan type',pd.DataFrame({k:cost(c[c.plan.isin(v)],s[s.plan.isin(v)],'year','drought') for k,v in (('yield plans',YIELD),('revenue plans',REVENUE),('farm-level plans',FARM),('all plans',sorted(s.plan.unique())))}).round(2).T)
    pp=col[col.stage.str.upper().isin(PREVENTED)]; show('Prevented planting share of the group indemnity %, by crop',(100*pp.pivot_table(index='crop',columns='group',values='indemnity',aggfunc='sum')/col.pivot_table(index='crop',columns='group',values='indemnity',aggfunc='sum'))[['drought','excess_moisture_flood']].round(1).T)
    f=s.assign(n=s.liability*pd.to_numeric(s.level)); f=f[f.plan.isin(FARM)]
    show('Corn insurance over time',pd.DataFrame({'liability_bn':s.groupby('year').liability.sum()/1e9,'acres_m':s[s.plan.isin(FARM)].groupby('year').planted.sum()/1e6,'mean_coverage_level':f.groupby('year').n.sum()/f.groupby('year').liability.sum(),'cat_share_of_acres':s[s.cat=='C'].groupby('year').planted.sum()/s[s.plan.isin(FARM)].groupby('year').planted.sum(),'subsidy_share':s.groupby('year').subsidy.sum()/s.groupby('year').premium.sum(),'revenue_share':s[s.plan.isin(REVENUE)].groupby('year').liability.sum()/s.groupby('year').liability.sum(),'not_farm_level_share':s[~s.plan.isin(FARM)].groupby('year').liability.sum()/s.groupby('year').liability.sum()}).round(2).T)
    t=tidy(col,sob); neg=t[(t.indemnity<0)]; print('\nnegative cells',len(neg),'of',len(t),'; lowest loss_percent',round(neg.loss_percent.min(),2),'; above 100%',(t.loss_percent>100).sum())
    p=t.pivot_table(index=KEY,columns='cause_group',values='loss_percent'); big=p[p['all']>=p.groupby(['region','crop'])['all'].transform(lambda x:x.quantile(.8))]
    print('worst fifth of years per state and crop: share where the largest group is drought',round((big.drop(columns='all').idxmax(axis=1)=='drought').groupby('crop').mean(),2).to_dict())
