"""Exploratory extension. Freeze the v1 models, fit an auxiliary sensor check."""
from train import load, windows, interval, OUT
import numpy as np, pandas as pd,json,math
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def rank(a,p):
    return float(np.sort(a)[min(len(a),math.ceil((len(a)+1)*p))-1])

def rolling(t,errors,initial):
    history=list(initial[-168:])
    widths=[]
    j=0
    for date in t:
        while j<len(t) and t[j]+pd.Timedelta(hours=6)<=date:
            history.append(errors[j])
            j+=1
        widths.append(rank(history[-168:],.9))
    return np.array(widths)

def main():
    d=load()
    d['bottom']=pd.read_csv('data/sensor.csv',index_col=0,parse_dates=True)['Bottom oil [degC]']
    def prepare(months):
        x,y,t=windows(d.iloc[:,:3],months)
        b=d.loc[t,'bottom'].to_numpy()
        a,i=x[:,-1,1:].T
        return np.c_[b,a,i,i*i,b-d.loc[t-pd.Timedelta(hours=6),'bottom'].to_numpy(),x[:,-1,1]-x[:,0,1],np.mean(x[:,:,2]**2,axis=1)],x[:,-1,0],y,t
    def proxy(X):
        return X[:,0]+model.predict(scale.transform(X))
    def heat(o,X):
        return o+c+k*(X[:,1]-o)+h*X[:,3]
    X,o,y,t=prepare(range(1,9))
    scale=StandardScaler().fit(X)
    model=Ridge(alpha=10).fit(scale.transform(X),o-X[:,0])
    c,k,h=json.loads((OUT/'model.json').read_text())['heat']
    X,o,y,t=prepare([10])
    gate=rank(abs(o-proxy(X)),.99)
    def robust(o,X):
        aux=proxy(X)
        flag=abs(o-aux)>gate
        return heat(np.where(flag,aux,o),X),flag
    cal=abs(y-robust(o,X)[0])
    q=rank(cal,.90)
    X,o,y,t=prepare([11,12])
    aux=proxy(X)
    base=heat(o,X)
    assert np.allclose(base,pd.read_csv('docs/forecasts.csv')['Heat balance'])
    err=abs(robust(o,X)[0]-y)
    radii=rolling(t,err,cal)
    print('gate',gate,'radius',q,'fixed',np.mean(err<=q),'rolling',np.mean(err<=radii),np.mean(radii)*2)
    for w in [q,radii]:
        print('interval score',np.mean(2*w+20*np.maximum(0,err-w)))
    records=[]
    for bias in [0,1,2,-2,3]:
        pred,flag=robust(o+bias,X)
        e=abs(pred-y)
        ref=abs(heat(o+bias,X)-y)
        records.append(dict(bias=bias,flags=int(flag.sum()),heat=float(ref.mean()),guard=float(e.mean()),coverage=float(np.mean(e<=q)),difference=float((e-ref).mean()),ci=interval(e,ref,t)))
    print(records)
    print("always proxy",abs(heat(aux,X)-y).mean())
    for name,bias in [("ramp",np.linspace(0,2,len(t))),("shared",2)]:
        z=X.copy()
        if name=="shared":z[:,0]+=2
        pg,fg=robust(o+bias,z)
        print(name,fg.sum(),abs(heat(o+bias,z)-y).mean(),abs(pg-y).mean(),np.mean(abs(pg-y)<=q))
    out=dict(gate=gate,radius=q,rows=records,mean=scale.mean_.tolist(),scale=scale.scale_.tolist(),coef=model.coef_.tolist(),intercept=float(model.intercept_),heat=[c,k,h])
    (OUT/'guard.json').write_text(json.dumps(out))
    pd.DataFrame(dict(oil=o,ambient=X[:,1],current=X[:,2],bottom=X[:,0],auxiliary=aux,observed=y,heat=base,guard=robust(o,X)[0],rolling_radius=radii),index=t).to_csv('docs/guard.csv',index_label='origin')
    (OUT/'audit.json').write_text(json.dumps(np.c_[o,aux,base,y].tolist()))
if __name__=='__main__':main()
