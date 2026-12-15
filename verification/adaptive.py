"""Prospective, target-specific adaptive ensemble post-processing.
No LLM, no future observations, no changing historical forecasts.
A fixed candidate is evaluated sequentially against the median.
"""
import json, math, statistics as st
from datetime import datetime,date,timedelta
from collections import defaultdict
from zoneinfo import ZoneInfo
from pathlib import Path
TZ=ZoneInfo("Europe/Istanbul")
MODELS={"ECMWF IFS","NOAA GFS","DWD ICON"}
FIELDS=("tmin","tmax")
MIN_TRAIN=30
MIN_TEST=30
WINDOW=90
LOOKBACK_DAYS=240
def num(v):return type(v) in (int,float) and math.isfinite(v)
def stamp(v):return datetime.fromisoformat(v)
def clip(x,a,b):return max(a,min(b,x))
def base(v):return st.median(v.values())
def fit(rows,names):
    # Shrunk inverse-MAE weights; no model can dominate; robust bounded offset.
    raw={n:1/(.5+st.mean(abs(r["values"][n]-r["actual"]) for r in rows)) for n in names}
    total=sum(raw.values());weights={n:.5/len(names)+.5*raw[n]/total for n in names}
    residuals=[r["actual"]-sum(weights[n]*r["values"][n] for n in names) for r in rows]
    offset=clip(st.median(residuals)*len(rows)/(len(rows)+20),-3,3)
    return {"weights":weights,"offset":offset}
def predict(params,v):
    if set(params["weights"])!=set(v):return None
    return clip(sum(params["weights"][n]*v[n] for n in v)+params["offset"],base(v)-3,base(v)+3)
def eligible(rows,cutoff):
    lower=cutoff.astimezone(TZ).date()-timedelta(days=LOOKBACK_DAYS)
    return [r for r in rows if r["available"]<=cutoff and r["issue"]<cutoff and date.fromisoformat(r["date"])>=lower][-WINDOW:]
def gate(rows,names,now):
    rows=sorted(rows,key=lambda r:r["issue"])
    validation=[]
    for i,r in enumerate(rows):
        if r["available"]>now:continue
        train=eligible(rows[:i],r["issue"])
        if len(train)<MIN_TRAIN:continue
        p=predict(fit(train,names),r["values"]);b=base(r["values"]);y=r["actual"]
        validation.append((abs(b-y),abs(p-y),b-y,p-y))
    train=eligible(rows,now);test=validation[-WINDOW:]
    result={"train_n":len(train),"test_n":len(test),"baseline_mae":None,"candidate_mae":None,"recent_baseline_mae":None,"recent_candidate_mae":None,"status":"collecting","params":None}
    if test:
        result["baseline_mae"]=round(st.mean(x[0] for x in test),4);result["candidate_mae"]=round(st.mean(x[1] for x in test),4)
        recent=test[-15:];result["recent_baseline_mae"]=round(st.mean(x[0] for x in recent),4);result["recent_candidate_mae"]=round(st.mean(x[1] for x in recent),4)
    if len(train)<MIN_TRAIN or len(test)<MIN_TEST:return result
    b,c=result["baseline_mae"],result["candidate_mae"]
    # Same prospective samples; minimum absolute & relative gain, no recent deterioration.
    ok=b-c>=max(.15,.05*b) and result["recent_candidate_mae"]<=result["recent_baseline_mae"] and abs(st.mean(x[3] for x in test))<=abs(st.mean(x[2] for x in test))+.15 and max(x[1] for x in test)<=max(x[0] for x in test)+1
    result["status"]="active" if ok else "baseline"
    if ok:result["params"]=fit(train,names)
    return result
def read(root,path):
    return [json.loads(p.read_text()) for p in sorted((root/path).glob("**/*.json"))]
def collect(root,now):
    from build import valid_obs
    ref=read(root,"data/reference/observations")
    local=[]
    for o in read(root,"data/observations"):
        valid_obs(o)
        if o["source_code"]=="A" and o["temp_qc"]:local.append({**o,"station":"cankaya"})
    obs={(o["station"],o["date"]):o for o in ref+local if o["temp_qc"] and stamp(o["available_at"])<=now and date.fromisoformat(o["date"])<now.astimezone(TZ).date()}
    snapshots=read(root,"data/reference/models")
    groups=defaultdict(dict)
    for m in snapshots:
        issue=stamp(m["retrieved_at"])
        if issue>now or m["model"] not in MODELS or m["point"] not in ({"cankaya"}|{s for s,_ in obs}):continue
        for d in m["days"]:
            if d["date"]!=(issue.astimezone(TZ).date()+timedelta(days=d["lead"])).isoformat():continue
            for field in FIELDS:
                v=d.get(field)
                if num(v) and -55<=v<=55:groups[(m["point"],issue.astimezone(TZ).date().isoformat(),d["date"],d["lead"],field)][m["model"]]=(v,issue)
    out=defaultdict(list)
    for (target,day,valid,lead,field),models in groups.items():
        o=obs.get((target,valid))
        if len(models)<2 or not o or not num(o.get(field)):continue
        issue=max(v[1] for v in models.values())
        available=stamp(o["available_at"])
        if available<=issue:continue
        names=tuple(sorted(models))
        out[(target,lead,field,names)].append({"date":valid,"issue":issue,"available":available,"values":{n:models[n][0] for n in names},"actual":o[field]})
    return out
def key(target,lead,field,names):return "|".join([target,str(lead),field,*sorted(names)])
def train(root,now):
    rows=collect(root,now);cells={}
    # Explicit state for each target even when there are no observations.
    from itertools import combinations
    for target in sorted({"cankaya","17130","LTAD","LTAC"}|{k[0] for k in rows}|{o["station"] for o in read(root,"data/reference/observations")}):
        for lead in range(1,8):
            for field in FIELDS:
                for n in (2,3):
                    for names in combinations(sorted(MODELS),n):
                        a=gate(rows.get((target,lead,field,names),[]),names,now)
                        cells[key(target,lead,field,names)]={"target":target,"lead":lead,"field":field,"models":list(names),**a}
    return {"schema":1,"algorithm":"adaptive-ensemble-v1","evaluated_at":now.isoformat(),"cells":cells}
def apply(state,target,lead,field,values):
    if len(values)<2:return base(values),False
    cell=state.get("cells",{}).get(key(target,lead,field,values),{})
    if cell.get("status")!="active":return base(values),False
    p=predict(cell["params"],values)
    return (p,True) if p is not None else (base(values),False)

def operational(root,now):
    from build import valid_obs
    obs=read(root,"data/reference/observations")
    for o in read(root,"data/observations"):
        valid_obs(o)
        if o["source_code"]=="A" and o["temp_qc"]:obs.append({**o,"station":"cankaya"})
    lookup={(o["station"],o["date"]):o for o in obs if o["temp_qc"] and stamp(o["available_at"])<=now and date.fromisoformat(o["date"])<now.astimezone(TZ).date()}
    rows=defaultdict(list)
    def add(target,issued,d,field,p,b,active):
        o=lookup.get((target,d["date"]))
        if not o or not all(num(v) for v in (p,b,o.get(field))) or not active:return
        if d["date"]!=(issued.astimezone(TZ).date()+timedelta(days=d["lead"])).isoformat():return
        if stamp(o["available_at"])<=issued:return
        rows[(target,d["lead"],field)].append((abs(p-o[field]),abs(b-o[field])))
    for r in read(root,"data/learning/reference_forecasts"):
        issued=stamp(r["issued_at"])
        if issued>now:continue
        for d in r["days"]:
            for f in FIELDS:add(r["target"],issued,d,f,d.get(f),d.get(f+"_baseline"),d.get(f+"_adaptive"))
    for r in read(root,"data/forecasts"):
        if r.get("status")=="deneme" or not r.get("issued_at"):continue
        issued=stamp(r["issued_at"])
        if issued>now:continue
        for d in r["days"]:
            for f in FIELDS:add("cankaya",issued,d,f,d.get(f),(d.get("local_baseline") or {}).get(f),d.get("adaptive"))
    return [{"target":k[0],"lead":k[1],"field":k[2],"n":len(v),"production_mae":round(st.mean(x[0] for x in v),4),"baseline_mae":round(st.mean(x[1] for x in v),4)} for k,v in sorted(rows.items())]

def main():
    from reference_collect import ROOT,write
    now=datetime.now(TZ);state=train(ROOT,now)
    state["operational"]=operational(ROOT,now)
    write(ROOT/"data/learning/state.json",state)
    write(ROOT/"data/learning/history"/(now.date().isoformat()+".json"),{"schema":1,"evaluated_at":now.isoformat(),"algorithm":state["algorithm"],"cells":{k:{p:v[p] for p in ("status","train_n","test_n","baseline_mae","candidate_mae")} for k,v in state["cells"].items() if v["train_n"] or v["test_n"]}})
    print("Learning status:",{s:sum(v["status"]==s for v in state["cells"].values()) for s in ("collecting","active","baseline")})
if __name__=="__main__":main()
