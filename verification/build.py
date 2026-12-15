"""Deterministic public verification and site data builder; standard library only."""
import json, math, statistics as st
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("Europe/Istanbul")
TARGET = "cankaya"
RAIN_MM = 1.0
MIN_TRAIN = 30
MIN_TEST = 30

def number(v):
    return type(v) in (int, float) and math.isfinite(v)

def mean(v):
    return round(st.mean(v), 4) if v else None

def ratio(a,b):
    return round(a/b,4) if b else None

def load(folder):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT/"data"/folder).glob("*.json"))]

def valid_run(r):
    assert r["schema"] == 1 and r["target"] == TARGET
    assert r["id"] == r["issued_date"]
    d0 = date.fromisoformat(r["issued_date"])
    if r["status"]!="deneme" and d0>=date(2026,12,14):
        evidence=r["aprs"]
        assert evidence["status"] in ("used","limited","unavailable")
        assert isinstance(evidence["summary"],str) and evidence["summary"].strip()
        assert isinstance(evidence["effect"],str) and evidence["effect"].strip()
        if evidence["status"]=="used":
            assert evidence.get("verified_stations",0)>=1
    if r["status"] != "deneme":
        dt = datetime.fromisoformat(r["issued_at"])
        assert dt.tzinfo and dt.astimezone(TZ).date() == d0
    assert len(r["days"]) == 7
    for k,d in enumerate(r["days"],1):
        assert d["lead"] == k and date.fromisoformat(d["date"]) == d0+timedelta(days=k)
        for field in ("tmin","tmax","rain_mm","wind_kmh"):
            assert d.get(field) is None or number(d[field])
        for f in ("rain_probability","frost_probability"):
            assert d.get(f) is None or (number(d[f]) and 0<=d[f]<=1)
        for f in ("rain_event","frost_event"):
            assert d.get(f) is None or type(d[f]) is bool
        for f in ("tmin_range","tmax_range"):
            a=d.get(f)
            assert a is None or (len(a)==2 and all(number(x) for x in a) and a[0]<=a[1])
        for f in ("tmin","tmax"):
            a=d.get(f+"_range")
            assert a is None or d.get(f) is None or a[0]<=d[f]<=a[1]
        assert not (number(d.get("tmin")) and number(d.get("tmax")) and d["tmin"]>d["tmax"])
        assert all(d.get(f) is None or d[f]>=0 for f in ("rain_mm","wind_kmh"))
        ref=d.get("reference") or {}
        for f in ("rain_probability","frost_probability"):
            assert ref.get(f) is None or (number(ref[f]) and 0<=ref[f]<=1)
    return r

def valid_obs(o):
    assert o["schema"]==1 and o["target"]==TARGET
    day=date.fromisoformat(o["date"])
    assert o["source_code"] in ("A","B","MGM-17130","LTAC","none")
    assert type(o.get("temp_qc")) is bool and type(o.get("rain_qc")) is bool
    assert type(o.get("wind_qc")) is bool
    if o["temp_qc"] or o["rain_qc"] or o["wind_qc"]:
        assert o["source_code"]!="none"
        dt=datetime.fromisoformat(o["available_at"])
        assert dt.tzinfo and dt.astimezone(TZ).date()>day
    if o["temp_qc"]:
        assert number(o.get("tmin")) and number(o.get("tmax")) and o["tmin"]<=o["tmax"]
        assert o.get("hour_bins",0)>=20 and o.get("max_gap_hours",99)<=3
    if o["rain_qc"]:
        assert number(o.get("rain_mm")) and o["rain_mm"]>=0 and o.get("rain_complete") is True
    if o["wind_qc"]:
        assert number(o.get("wind_kmh")) and o["wind_kmh"]>=0 and o.get("wind_complete") is True
    return o

def matches(runs,observations,asof):
    # Fixed verification target: A only; never silently switch station.
    obs={}
    for o in observations:
        valid_obs(o)
        if o["source_code"]!="A": continue
        key=o["date"]
        if key in obs: raise ValueError("duplicate primary observation day "+key)
        obs[key]=o
    seen=set(); out=[]
    for r in runs:
        valid_run(r)
        if r["id"] in seen: raise ValueError("duplicate issue date")
        seen.add(r["id"])
        if r["status"]=="deneme": continue
        issued=datetime.fromisoformat(r["issued_at"])
        for d in r["days"]:
            if d["date"]>=asof: continue
            o=obs.get(d["date"])
            if o and o.get("available_at") and datetime.fromisoformat(o["available_at"]).astimezone(TZ).date().isoformat()>asof: o=None
            out.append({"issue":r["issued_date"],"issued_at":issued.isoformat(),"date":d["date"],"lead":d["lead"],"forecast":d,"obs":o,"method":r["method"],"aprs_status":(r.get("aprs") or {}).get("status","unavailable")})
    return out

def scored(rows,field):
    q="temp_qc" if field in ("tmin","tmax") else "wind_qc" if field=="wind_kmh" else "rain_qc"
    return [(r,r["forecast"][field],r["obs"][field]) for r in rows if r["obs"] and r["obs"].get(q) and number(r["forecast"].get(field)) and number(r["obs"].get(field))]

def continuous(rows,field):
    pairs=scored(rows,field)
    e=[p-a for _,p,a in pairs]
    same=[(p,a,r["forecast"]["reference"][field]) for r,p,a in pairs if number((r["forecast"].get("reference") or {}).get(field))]
    me=mean([abs(p-a) for p,a,b in same]); ref=mean([abs(b-a) for p,a,b in same])
    ranges=[(r["forecast"][field+"_range"],r["obs"][field]) for r in rows if field in ("tmin","tmax") and r["obs"] and r["obs"].get("temp_qc") and r["forecast"].get(field+"_range") is not None]
    return {"n":len(e),"mae":mean([abs(x) for x in e]),"rmse":round(math.sqrt(st.mean(x*x for x in e)),4) if e else None,"bias":mean(e),"paired_n":len(same),"paired_mae":me,"reference_mae":ref,"mae_skill":round(1-me/ref,4) if ref and me is not None else None,"range_n":len(ranges),"range_coverage":ratio(sum(lo<=v<=hi for (lo,hi),v in ranges),len(ranges)),"range_width":mean([hi-lo for (lo,hi),v in ranges])}

def events(rows,kind):
    q="rain_qc" if kind=="rain" else "temp_qc"; field="rain_mm" if kind=="rain" else "tmin"
    probs=[]; categories=[]; paired=[]
    for r in rows:
        o=r["obs"]; f=r["forecast"]
        if not o or not o.get(q) or not number(o.get(field)): continue
        y=int(o[field]>=RAIN_MM if kind=="rain" else o[field]<0)
        p=f.get(kind+"_probability"); e=f.get(kind+"_event")
        if number(p):
            probs.append((p,y))
            b=(f.get("reference") or {}).get(kind+"_probability")
            if number(b): paired.append((p,b,y))
        if type(e) is bool: categories.append((int(e),y))
        elif number(p): categories.append((int(p>=0.5),y))
    h=sum(p==1 and y==1 for p,y in categories); fa=sum(p==1 and y==0 for p,y in categories); m=sum(p==0 and y==1 for p,y in categories)
    bs=mean([(p-y)**2 for p,y in probs]); pbs=mean([(p-y)**2 for p,b,y in paired]); rbs=mean([(b-y)**2 for p,b,y in paired])
    return {"n":len(probs),"brier":bs,"paired_n":len(paired),"paired_brier":pbs,"reference_brier":rbs,"brier_skill":round(1-pbs/rbs,4) if rbs and pbs is not None else None,"categorical_n":len(categories),"hits":h,"false_alarms":fa,"misses":m,"pod":ratio(h,h+m),"far":ratio(fa,h+fa),"csi":ratio(h,h+fa+m)}

def summary(rows):
    return {"due":len(rows),"observed":sum(bool(r["obs"] and (r["obs"]["temp_qc"] or r["obs"]["rain_qc"] or r["obs"]["wind_qc"])) for r in rows),"tmin":continuous(rows,"tmin"),"tmax":continuous(rows,"tmax"),"rain_mm":continuous(rows,"rain_mm"),"wind_kmh":continuous(rows,"wind_kmh"),"rain":events(rows,"rain"),"frost":events(rows,"frost")}

def calibration(rows,field,lead):
    # Compare raw reference with a prospective mean-bias correction, using
    # observations available before each issue only. Never activate here.
    candidates=[]
    for r,p,a in scored([r for r in rows if r["lead"]==lead],field):
        ref=r["forecast"].get("reference") or {}
        if ref.get("name") and number(ref.get(field)):
            candidates.append((r,ref["name"],ref[field],a))
    results=[]
    for name in sorted({x[1] for x in candidates}):
        pairs=sorted([x for x in candidates if x[1]==name],key=lambda x:x[0]["date"])
        errors=[]; raw=[]; used=[]
        for r,_,p,a in pairs:
            t=datetime.fromisoformat(r["issued_at"])
            history=[b-y for old,_,b,y in pairs if old["date"]<r["date"] and datetime.fromisoformat(old["obs"]["available_at"])<t]
            if len(history)<MIN_TRAIN: continue
            correction=max(-3,min(3,st.mean(history[-90:])))
            raw.append(abs(p-a));errors.append(abs(p-correction-a));used.append(r["date"])
        n=len(errors); a=mean(raw); b=mean(errors)
        results.append({"reference":name,"field":field,"lead":lead,"n":n,"raw_mae":a,"corrected_mae":b,"status":"review_candidate" if n>=MIN_TEST and a is not None and a-b>=0.1 else "insufficient_or_no_gain","first_test":used[0] if used else None,"last_test":used[-1] if used else None})
    return results

def local_comparison(rows):
    out=[]
    for k in range(1,8):
        result={"lead":k}
        for field in ("tmin","tmax"):
            paired=[]
            for r,p,a in scored([r for r in rows if r["lead"]==k and r["aprs_status"]=="used"],field):
                b=r["forecast"].get("local_baseline") or {}
                if b.get("name") and number(b.get(field)):paired.append((p,a,b[field]))
            final=mean([abs(p-a) for p,a,b in paired]);base=mean([abs(b-a) for p,a,b in paired])
            result[field]={"n":len(paired),"with_aprs_mae":final,"baseline_mae":base,"gain":round(base-final,4) if base is not None and final is not None else None}
        out.append(result)
    return out

def build(runs,obs,asof):
    rows=matches(runs,obs,asof)
    leads=[{"lead":k,**summary([r for r in rows if r["lead"]==k])} for k in range(1,8)]
    months=[{"month":m,**summary([r for r in rows if r["date"].startswith(m)])} for m in sorted({r["date"][:7] for r in rows})]
    rolling={str(n):[{"lead":k,**summary([r for r in rows if r["lead"]==k and r["date"]>=(date.fromisoformat(asof)-timedelta(days=n)).isoformat()])} for k in range(1,8)] for n in (30,90)}
    daily=[]
    for r in rows:
        o=r["obs"]; f=r["forecast"]
        daily.append({"issue":r["issue"],"date":r["date"],"lead":r["lead"],"method":r["method"],"tmin":f.get("tmin"),"tmax":f.get("tmax"),"tmin_observed":o["tmin"] if o and o["temp_qc"] else None,"tmax_observed":o["tmax"] if o and o["temp_qc"] else None,"rain_probability":f.get("rain_probability"),"rain_observed":o["rain_mm"] if o and o["rain_qc"] else None})
    return {"schema":1,"asof":asof,"runs":sorted(runs,key=lambda r:r["issued_date"],reverse=True),"metrics":{"local_comparison":local_comparison(rows),"all":leads,"rolling":rolling,"monthly":months,"unique_observation_days":len({r["date"] for r in rows if r["obs"] and r["obs"]["temp_qc"]}),"calibration":[x for k in range(1,8) for f in ("tmin","tmax") for x in calibration(rows,f,k)],"daily":daily}}

def main():
    runs=load("forecasts"); obs=load("observations")
    asof=datetime.now(TZ).date().isoformat()
    payload=build(runs,obs,asof)
    from reference_score import build_reference
    payload['reference_network']=build_reference(ROOT,asof)
    payload["generated_at"]=datetime.now(TZ).isoformat()
    payload["reviews"]={r["id"]:r for r in load("reviews")}
    lp=ROOT/"data/learning/state.json"
    payload["learning"]=json.loads(lp.read_text()) if lp.exists() else None
    np=ROOT/"data/network/status.json"
    payload["network"]=json.loads(np.read_text()) if np.exists() else None
    revisions={r["id"]:r for r in load("revisions")}
    for r in payload["runs"]:
        if r["id"] in revisions and r["status"]=="deneme":
            revision=revisions[r["id"]]
            valid_run(revision)
            r.update(revision)
    output=ROOT/"docs"/"data"/"site.json";output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False,indent=2)+"\n",encoding="utf-8")
    print("Built",len(runs),"runs;",len(payload["metrics"]["daily"]),"due matches;",payload["metrics"]["unique_observation_days"],"verified temperature days.")
if __name__=="__main__": main()
