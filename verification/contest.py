"""Monthly contest: may a station switch to a better forecasting method?

Temperature: 16 fixed candidates. The best one is picked on older days only,
then has to beat the current method on the latest 180 days it was not picked
on. Frost: three ways to state the probability, compared on the last year.
A switch needs a gain that is both useful (MIN_GAIN) and unlikely to be luck:
the lower 5 % bound of a week-block bootstrap must stay above zero.
Otherwise nothing changes. Every contest is written to method.json.
"""
import json,random,statistics as st
from collections import defaultdict
from datetime import datetime,timedelta
from itertools import product
from calibration import DEFAULT,FIELDS,FROST_DEFAULT,LATENCY,TZ,evaluate,frost_rows,history
CANDIDATES=[{"window":w,"season":s,"power":p} for w,s,p in product((45,60,90,120),(20,30),(1,2))]
CONFIRM=180;MIN_GAIN={"temperature":.01,"frost":.03};MIN_DAYS={"temperature":100,"frost":200};MIN_FROST_DAYS=20;ROUNDS=2000
def lower_bound(gains):
    """gains: {day: improvement}. Weeks are resampled because days in a row are alike."""
    weeks=defaultdict(list)
    for d,g in gains.items():weeks[d.toordinal()//7].append(g)
    w=list(weeks.values());rng=random.Random(20261228);means=[]
    for _ in range(ROUNDS):
        pick=[x for _ in w for x in rng.choice(w)];means.append(sum(pick)/len(pick))
    return sorted(means)[int(.05*ROUNDS)]
def daily(cells):
    """Mean over leads and fields per day; cells: [{day: loss}]"""
    out=defaultdict(list)
    for c in cells:
        for d,v in c.items():out[d].append(v)
    return {d:st.mean(v) for d,v in out.items()}
def paired(old,new):
    """Same days and cells only."""
    a=[];b=[]
    for x,y in zip(old,new):
        both=x.keys()&y.keys();a.append({d:x[d] for d in both});b.append({d:y[d] for d in both})
    return daily(a),daily(b)
def verdict(old,new,kind):
    a,b=paired(old,new);n=len(a)
    if n<MIN_DAYS[kind]:return {"days":n,"switch":False,"reason":"too few days"}
    before,after=st.mean(a.values()),st.mean(b.values());gain=(before-after)/before if before else 0;low=lower_bound({d:a[d]-b[d] for d in a})
    ok=gain>=MIN_GAIN[kind] and low>0
    return {"days":n,"before":round(before,4),"after":round(after,4),"gain":round(gain,4),"lower_bound":round(low,5),"switch":ok,"reason":"better" if ok else "gain too small" if gain<MIN_GAIN[kind] else "could be luck"}
def temperature(X,Y,latency,today,current):
    split=today-timedelta(days=CONFIRM);loss={}
    for i,cfg in enumerate(CANDIDATES if current in CANDIDATES else [current]+CANDIDATES):
        older=[];latest=[]
        for k in range(1,8):
            for f in FIELDS:
                e={r[0]:abs(r[1]) for r in evaluate(X[(k,f)],Y[f],k,latency,today,cfg,900)}
                older.append({d:v for d,v in e.items() if d<split});latest.append({d:v for d,v in e.items() if d>=split})
        loss[i]=(cfg,older,latest)
    now=next(v for v in loss.values() if v[0]==current)
    def score(v):
        a,b=paired(now[1],v[1]);return st.mean(b.values())/st.mean(a.values()) if a else 9
    best=min(loss.values(),key=score)
    if best[0]==current:return current,{"candidate":current,"switch":False,"reason":"current is best","days":len(daily(now[2]))}
    v=verdict(now[2],best[2],"temperature")
    return (best[0] if v["switch"] else current),{"candidate":best[0],**v}
def frost(X,Y,latency,today,cfg,current):
    # The ensemble share has no archive yet; the share of the six models,
    # moved by the same correction, stands in for it.
    column={"ensemble":3,"errors":2,"blend":4};loss={k:[] for k in column};events=set()
    for k in range(1,8):
        rows=frost_rows(evaluate(X[(k,"tmin")],Y["tmin"],k,latency,today,cfg,730),Y["tmin"],k,latency,today-timedelta(days=365))
        events|={r[0] for r in rows if r[1]}
        for name,i in column.items():loss[name].append({r[0]:(r[i]-r[1])**2 for r in rows})
    if len(events)<MIN_FROST_DAYS:return current,{"switch":False,"reason":"too few frost days","events":len(events)}
    best=min(loss,key=lambda k:st.mean(daily(loss[k]).values()))
    if best==current:return current,{"candidate":best,"switch":False,"reason":"current is best","events":len(events)}
    v=verdict(loss[current],loss[best],"frost")
    return (best if v["switch"] else current),{"candidate":best,"events":len(events),**v}
def run(root,now,targets=("17130","LTAC")):
    path=root/"data/learning/method.json";doc=json.loads(path.read_text()) if path.exists() else {"schema":1,"stations":{},"contests":[]}
    today=now.date();entry={"date":today.isoformat(),"stations":{}}
    for t in targets:
        X,Y=history(root,t);old=doc["stations"].get(t,{"temperature":DEFAULT,"frost":FROST_DEFAULT});lat=LATENCY[t]
        cfg,a=temperature(X,Y,lat,today,old["temperature"]);kind,b=frost(X,Y,lat,today,cfg,old["frost"])
        doc["stations"][t]={"temperature":cfg,"frost":kind};entry["stations"][t]={"temperature":a,"frost":b}
        print(t,json.dumps(entry["stations"][t]))
    doc["contests"]=([entry]+doc["contests"])[:36]
    return doc
def main():
    from reference_collect import ROOT,write
    write(ROOT/"data/learning/method.json",run(ROOT,datetime.now(TZ)))
if __name__=="__main__":main()
