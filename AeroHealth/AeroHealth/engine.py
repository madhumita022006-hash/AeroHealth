from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
ROOT=Path(__file__).parent
COLS=['engine','cycle']+[f'op{i}' for i in range(1,4)]+[f's{i}' for i in range(1,22)]
SENSORS=['s2','s3','s4','s7','s8','s9','s11','s12','s13','s14','s15','s17','s20','s21']

def demo():
    rng=np.random.default_rng(42); rows=[]
    for unit in range(1,81):
        life=int(rng.integers(100,230)); offset=rng.normal(0,.12,21)
        for c in range(1,life+1):
            wear=(c/life)**2
            readings=offset+np.linspace(.8,2,21)*wear*np.where(np.arange(21)%3==0,-1,1)+rng.normal(0,.09,21)
            rows.append([unit,c,0,0,100,*readings])
    return pd.DataFrame(rows,columns=COLS)

def load(path):
    d=pd.read_csv(path,sep=r'\s+',header=None)
    if d.shape[1]!=26: raise ValueError('Expected 26 C-MAPSS columns')
    d.columns=COLS
    if not np.isfinite(d.to_numpy()).all() or d.duplicated(['engine','cycle']).any() or (d[['engine','cycle']]<=0).any().any(): raise ValueError('Invalid or duplicate records')
    return d.sort_values(['engine','cycle'])

def features(d):
    d=d.sort_values(['engine','cycle']).copy()
    for s in SENSORS:
        d[s+'_avg']=d.groupby('engine')[s].transform(lambda x:x.rolling(5,min_periods=1).mean())
    return d

F=['cycle']+[s+'_avg' for s in SENSORS]
def build():
    p=ROOT/'data'; paths=[p/x for x in ['train_FD001.txt','test_FD001.txt','RUL_FD001.txt']]
    if any(x.exists() for x in paths) and not all(x.exists() for x in paths): raise ValueError('Place all three FD001 files in data/')
    nasa=all(x.exists() for x in paths)
    d=features(load(paths[0]) if nasa else demo()); d['rul']=d.groupby('engine').cycle.transform('max')-d.cycle
    a,b=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(d,groups=d.engine))
    train=d.iloc[a]; hold=d.iloc[b]
    if nasa:
        train=d; test=features(load(paths[1])); labels=pd.read_csv(paths[2],header=None,sep=r'\s+')[0].to_numpy(); ids=sorted(test.engine.unique())
        if len(labels)!=len(ids) or not np.isfinite(labels).all() or (labels<0).any(): raise ValueError('Invalid RUL labels')
        test['rul']=test.engine.map(dict(zip(ids,labels)))+test.groupby('engine').cycle.transform('max')-test.cycle
        latest=test.groupby('engine').tail(1)
    else:
        # Truncate each unseen engine at a deterministic observation point.
        rng=np.random.default_rng(12); ends={i:int(rng.integers(35,g.cycle.max())) for i,g in hold.groupby('engine')}; test=hold[hold.cycle<=hold.engine.map(ends)].copy(); latest=test.groupby('engine').tail(1)
    model=RandomForestRegressor(n_estimators=70,min_samples_leaf=5,random_state=42,n_jobs=2).fit(train[F],train.rul)
    pred=model.predict(latest[F]); actual=latest.rul.to_numpy(); base=np.repeat(train.rul.median(),len(actual))
    metrics={'mae':round(mean_absolute_error(actual,pred),2),'rmse':round(float(np.sqrt(mean_squared_error(actual,pred))),2),'r2':round(r2_score(actual,pred),3),'baseline_mae':round(mean_absolute_error(actual,base),2),'test_engines':len(actual),'train_engines':int(train.engine.nunique())}
    normal=train[train.cycle<=20]; iso=IsolationForest(n_estimators=60,random_state=42,contamination=.05).fit(normal[F[1:]])
    test=test.copy(); test['prediction']=model.predict(test[F]); test['anomaly']=iso.predict(test[F[1:]])==-1
    test['health']=(100*test.prediction/125).clip(0,100)
    fleet=test.groupby('engine').tail(1).copy(); fleet['priority']=np.select([fleet.prediction<=30,fleet.prediction<=60],['High','Watch'],default='Routine')
    return {'source':'NASA C-MAPSS FD001 (simulation)' if nasa else 'Synthetic demonstration — not NASA data','metrics':metrics,'test':test,'fleet':fleet,'importance':dict(zip(F,model.feature_importances_))}
