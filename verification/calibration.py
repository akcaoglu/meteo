"""Station-specific statistical correction of several weather models.

For every target, lead day and variable each model gets its own bias
estimate from past errors (last 60 days plus the same season a year ago);
corrected models are averaged with inverse error-variance weights.

History = retrospective archive (data/backtest) + live snapshots. Only errors
that could have been known on the issue day are used. A cell is active only
when it beats the plain model median on the last year of sequential tests.
"""
import csv,json,math,statistics as st
from collections import defaultdict
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
TZ=ZoneInfo("Europe/Istanbul")
FIELDS=("tmin","tmax")
MODELS=("ECMWF IFS","ECMWF AIFS","NOAA GFS","DWD ICON","CMC GEM","UKMO")
CORE=("ECMWF IFS","NOAA GFS","DWD ICON")   # the median used until version 1.2
# Days until an observation is normally published, used in the sequential test.
LATENCY={"17130":6,"LTAC":1}
WINDOW=60;SEASON=20;SHRINK=5;MIN_ERRORS=15;MIN_MODELS=2
TEST_DAYS=365;MIN_TEST=120
ALGORITHM="bias-variance-v2"
def num(v):return type(v) in (int,float) and math.isfinite(v)
def median(values):
    v=[x for x in values if num(x)]
    return st.median(v) if v else None
def quantile(values,q):
    v=sorted(values);i=q*(len(v)-1);a=int(i)
    return v[a]+(v[min(a+1,len(v)-1)]-v[a])*(i-a)
def history(root,target):
    """{(lead,field):{date:{model:value}}}, {field:{date:observed}}"""
    X=defaultdict(lambda:defaultdict(dict));Y={f:{} for f in FIELDS}
    path=Path(root)/"data/backtest"/(target+".csv")
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                d=date.fromisoformat(r["date"])
                for col,v in r.items():
                    if not v or col=="date":continue
                    if col.startswith("obs_"):Y[col[4:]][d]=float(v)
                    else:
                        m,k,f=col.split("|");X[(int(k),f)][d][m]=float(v)
    for p in sorted((Path(root)/"data/reference/observations"/target).glob("*.json")):
        o=json.loads(p.read_text())
        if o.get("temp_qc"):
            for f in FIELDS:
                if num(o.get(f)):Y[f][date.fromisoformat(o["date"])]=o[f]
    for p in sorted((Path(root)/"data/reference/models").glob(f"*/*-{target}.json")):
        m=json.loads(p.read_text())
        if m["model"] not in MODELS:continue
        issued=datetime.fromisoformat(m["retrieved_at"]).astimezone(TZ).date()
        for d in m["days"]:
            valid=date.fromisoformat(d["date"])
            if d["lead"]<1 or valid!=issued+timedelta(days=d["lead"]):continue
            for f in FIELDS:
                if num(d.get(f)):X[(d["lead"],f)][valid][m["model"]]=d[f]
    return X,Y
def errors(X,Y,upto,season_day):
    """Known forecast errors per model: dates <= upto, never later."""
    days=[upto-timedelta(days=i) for i in range(WINDOW)]
    try:c=season_day.replace(year=season_day.year-1)
    except ValueError:c=season_day-timedelta(days=365)
    days+=[c+timedelta(days=i) for i in range(-SEASON,SEASON)]
    out=defaultdict(list)
    for d in days:
        if d>upto or d not in Y:continue
        for m,v in X.get(d,{}).items():out[m].append(v-Y[d])
    return out
def combine(err,values):
    """Corrected weighted mean, or None when too little is known."""
    total=weight=0;used={}
    for m,v in sorted(values.items()):
        e=err.get(m,[])
        if not num(v) or len(e)<MIN_ERRORS:continue
        bias=sum(e)/(len(e)+SHRINK)
        w=1/(sum((x-bias)**2 for x in e)/len(e)+.3)
        total+=w*(v-bias);weight+=w;used[m]={"bias":round(bias,2),"n":len(e),"w":w}
    if len(used)<MIN_MODELS:return None,{}
    for u in used.values():u["weight"]=round(u.pop("w")/weight,3)
    return total/weight,used
def evaluate(X,Y,lead,latency,end):
    rows=[]
    for i in range(TEST_DAYS,0,-1):
        d=end-timedelta(days=i)
        if d not in Y or d not in X:continue
        known=d-timedelta(days=lead+latency)
        p,_=combine(errors(X,Y,known,d),X[d]);b=median(X[d].get(m) for m in CORE)
        if p is None or b is None:continue
        last=Y.get(d-timedelta(days=lead+1))
        rows.append((d,p-Y[d],b-Y[d],last-Y[d] if last is not None else None))
    return rows
def mae(v):
    v=[abs(x) for x in v if x is not None]
    return round(st.mean(v),3) if v else None
def cell(rows):
    p=[r[1] for r in rows];b=[r[2] for r in rows];recent=rows[-60:]
    c={"n":len(rows),"status":"collecting","mae":mae(p),"median_mae":mae(b),"persistence_mae":mae([r[3] for r in rows]),"bias":round(st.mean(p),2) if p else None,"median_bias":round(st.mean(b),2) if b else None,"recent_mae":mae([r[1] for r in recent]),"recent_median_mae":mae([r[2] for r in recent]),"first":rows[0][0].isoformat() if rows else None,"last":rows[-1][0].isoformat() if rows else None}
    if len(rows)<MIN_TEST:return c
    ok=c["mae"]<=.98*c["median_mae"] and c["recent_mae"]<=1.1*c["recent_median_mae"]
    c["status"]="active" if ok else "baseline"
    e=p if ok else b
    # Empirical 80 % band: observed = forecast - error.
    c["band"]=[round(-quantile(e,.9),2),round(-quantile(e,.1),2)]
    return c
def train(root,now,targets=("17130","LTAC")):
    today=now.astimezone(TZ).date();cells={}
    for t in targets:
        X,Y=history(root,t)
        for k in range(1,8):
            for f in FIELDS:
                cells[f"{t}|{k}|{f}"]={"target":t,"lead":k,"field":f,**cell(evaluate(X[(k,f)],Y[f],k,LATENCY.get(t,6),today))}
    return {"schema":2,"algorithm":ALGORITHM,"evaluated_at":now.isoformat(),"cells":cells}
def forecast(state,hist,target,issue_day,lead,field,values):
    """(value, active, band, used models). Falls back to the model median."""
    base=median(values.values());c=state.get("cells",{}).get(f"{target}|{lead}|{field}",{})
    band=c.get("band")
    if c.get("status")!="active" or not hist:return base,False,band,{}
    X,Y=hist;valid=issue_day+timedelta(days=lead)
    p,used=combine(errors(X[(lead,field)],Y[field],issue_day-timedelta(days=1),valid),values)
    if p is None:return base,False,None,{}
    return p,True,band,used
def main():
    from reference_collect import ROOT,write
    state=train(ROOT,datetime.now(TZ));write(ROOT/"data/learning/state.json",state)
    for k,c in state["cells"].items():print(k,c["status"],"n",c["n"],"mae",c["mae"],"median",c["median_mae"],"persistence",c["persistence_mae"],"band",c.get("band"))
if __name__=="__main__":main()
