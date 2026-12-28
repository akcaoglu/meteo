"""Station-specific statistical correction of several weather models.

For every target, lead day and variable each model gets its own bias
estimate from past errors (a recent window plus the same season a year ago);
corrected models are averaged with inverse error-variance weights. The window
and weighting of each station are chosen by the monthly contest (contest.py).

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
# window: recent days, season: +- days a year ago, power: weight = 1/variance**power
DEFAULT={"window":60,"season":20,"power":1}
FROST_DEFAULT="ensemble"  # ensemble share; "errors" and "blend" must win the contest
SHRINK=5;MIN_ERRORS=15;MIN_MODELS=2
TEST_DAYS=365;MIN_TEST=120;MIN_FROST_ERRORS=60
ALGORITHM="bias-variance-v3"
def methods(root):
    path=Path(root)/"data/learning/method.json"
    return json.loads(path.read_text())["stations"] if path.exists() else {}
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
def errors(X,Y,upto,season_day,cfg=DEFAULT):
    """Known forecast errors per model: dates <= upto, never later."""
    days=[upto-timedelta(days=i) for i in range(cfg["window"])]
    try:c=season_day.replace(year=season_day.year-1)
    except ValueError:c=season_day-timedelta(days=365)
    days+=[c+timedelta(days=i) for i in range(-cfg["season"],cfg["season"])]
    out=defaultdict(list)
    for d in days:
        if d>upto or d not in Y:continue
        for m,v in X.get(d,{}).items():out[m].append(v-Y[d])
    return out
def combine(err,values,cfg=DEFAULT):
    """Corrected weighted mean, or None when too little is known."""
    total=weight=0;used={}
    for m,v in sorted(values.items()):
        e=err.get(m,[])
        if not num(v) or len(e)<MIN_ERRORS:continue
        bias=sum(e)/(len(e)+SHRINK)
        w=1/(sum((x-bias)**2 for x in e)/len(e)+.3)**cfg["power"]
        total+=w*(v-bias);weight+=w;used[m]={"bias":round(bias,2),"n":len(e),"w":w}
    if len(used)<MIN_MODELS:return None,{}
    for u in used.values():u["weight"]=round(u.pop("w")/weight,3)
    return total/weight,used
def below(values):
    v=[x for x in values if num(x)]
    return sum(x<0 for x in v)/len(v)
def frost_chance(value,errs):
    """Share of past errors that would put the measured minimum below 0 C."""
    return (sum(value-e<0 for e in errs)+.5)/(len(errs)+1) if len(errs)>=MIN_FROST_ERRORS else None
def evaluate(X,Y,lead,latency,end,cfg=DEFAULT,days=TEST_DAYS):
    """Sequential test: (day, error, median error, persistence error, forecast, model share below 0)."""
    rows=[]
    for i in range(days,0,-1):
        d=end-timedelta(days=i)
        if d not in Y or d not in X:continue
        known=d-timedelta(days=lead+latency)
        p,_=combine(errors(X,Y,known,d,cfg),X[d],cfg);b=median(X[d].get(m) for m in CORE)
        if p is None or b is None:continue
        last=Y.get(d-timedelta(days=lead+1))
        # Models are moved by the same correction as the published ensemble members.
        rows.append((d,p-Y[d],b-Y[d],last-Y[d] if last is not None else None,p,below([v+p-b for v in X[d].values()])))
    return rows
def frost_rows(rows,Y,lead,latency,start):
    """(day, frost?, chance from errors, model share, blend); only errors known at issue time."""
    out=[]
    for d,*_,p,share in rows:
        if d<start:continue
        limit=d-timedelta(days=lead+latency);c=frost_chance(p,[r[1] for r in rows if r[0]<=limit])
        if c is not None:out.append((d,Y[d]<0,c,share,(c+share)/2))
    return out
def brier(rows,i):return round(st.mean((r[i]-r[1])**2 for r in rows),4) if rows else None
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
    today=now.astimezone(TZ).date();cells={};chosen=methods(root);used={}
    start=today-timedelta(days=TEST_DAYS)
    for t in targets:
        X,Y=history(root,t);cfg=chosen.get(t,{}).get("temperature",DEFAULT);lat=LATENCY.get(t,6)
        used[t]={"temperature":cfg,"frost":chosen.get(t,{}).get("frost",FROST_DEFAULT)}
        for k in range(1,8):
            for f in FIELDS:
                # Two years give the frost test enough earlier errors; scores use the last year.
                full=evaluate(X[(k,f)],Y[f],k,lat,today,cfg,2*TEST_DAYS if f=="tmin" else TEST_DAYS)
                c=cell([r for r in full if r[0]>=start])
                if f=="tmin":
                    fr=frost_rows(full,Y[f],k,lat,start);e=[r[1] for r in full]
                    c["frost"]={"n":len(fr),"events":sum(r[1] for r in fr),"errors":brier(fr,2),"models":brier(fr,3),"blend":brier(fr,4)}
                    if len(e)>=MIN_FROST_ERRORS:c["error_quantiles"]=[round(quantile(e,i/100),2) for i in range(101)]
                cells[f"{t}|{k}|{f}"]={"target":t,"lead":k,"field":f,**c}
    return {"schema":3,"algorithm":ALGORITHM,"evaluated_at":now.isoformat(),"methods":used,"cells":cells}
def forecast(state,hist,target,issue_day,lead,field,values):
    """(value, active, band, used models). Falls back to the model median."""
    base=median(values.values());c=state.get("cells",{}).get(f"{target}|{lead}|{field}",{})
    band=c.get("band");cfg=state.get("methods",{}).get(target,{}).get("temperature",DEFAULT)
    if c.get("status")!="active" or not hist:return base,False,band,{}
    X,Y=hist;valid=issue_day+timedelta(days=lead)
    p,used=combine(errors(X[(lead,field)],Y[field],issue_day-timedelta(days=1),valid,cfg),values,cfg)
    if p is None:return base,False,None,{}
    return p,True,band,used
def frost(state,target,lead,value,lows,ensemble):
    """Frost probability and the method that produced it; lows already carry the correction."""
    kind=state.get("methods",{}).get(target,{}).get("frost",FROST_DEFAULT)
    c=state.get("cells",{}).get(f"{target}|{lead}|tmin",{});q=c.get("error_quantiles")
    chance=frost_chance(value,q) if q and c.get("status")=="active" else None
    if kind=="ensemble" or chance is None:return ensemble,"ensemble"
    return round(chance if kind=="errors" else (chance+below(lows))/2,2),kind
def main():
    from reference_collect import ROOT,write
    state=train(ROOT,datetime.now(TZ));write(ROOT/"data/learning/state.json",state)
    for k,c in state["cells"].items():print(k,c["status"],"n",c["n"],"mae",c["mae"],"median",c["median_mae"],"persistence",c["persistence_mae"],"band",c.get("band"))
if __name__=="__main__":main()
