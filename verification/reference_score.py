"""Separate airport model verification."""
import json,statistics,math
from datetime import date,datetime,timedelta
from pathlib import Path
from collections import defaultdict
from zoneinfo import ZoneInfo
TZ=ZoneInfo("Europe/Istanbul")
CORE=("ECMWF IFS","NOAA GFS","DWD ICON")
def load(root):
    return [json.loads(p.read_text()) for p in sorted(root.glob("**/*.json"))]
def avg(xs):return round(statistics.mean(xs),3) if xs else None
def evaluate(observations,models,asof):
    obs={(o["station"],o["date"]):o for o in observations if o["temp_qc"] and o["date"]<asof and datetime.fromisoformat(o["available_at"]).astimezone(TZ).date().isoformat()<=asof}
    pairs=defaultdict(dict)
    for r in models:
        if r["point"]=="cankaya":continue
        issued=datetime.fromisoformat(r["retrieved_at"]).astimezone(TZ).date()
        for d in r["days"]:
            if d["date"]!=(issued+timedelta(days=d["lead"])).isoformat() or d["date"]>=asof:continue
            o=obs.get((r["point"],d["date"]))
            if not o:continue
            for f in ("tmin","tmax"):
                if type(d.get(f)) in (int,float) and math.isfinite(d[f]):
                    pairs[(r["point"],d["lead"],f,d["date"])][r["model"]]=d[f]-o[f]
    grouped=defaultdict(list);common=defaultdict(list)
    for (station,lead,f,day),errors in pairs.items():
        for m,e in errors.items():grouped[(station,lead,f,m)].append(e)
        # Same days for all models that existed from the start of the archive.
        if all(m in errors for m in CORE):
            for m in CORE:
                e=errors[m]
                common[(station,lead,f,m)].append(e)
    rows=[]
    for (s,l,f,m),e in sorted(grouped.items()):
        c=common[(s,l,f,m)]
        rows.append({"station":s,"lead":l,"field":f,"model":m,"n":len(e),"mae":avg([abs(x) for x in e]),"bias":avg(e),"common_n":len(c),"common_mae":avg([abs(x) for x in c])})
    return rows
def build_reference(root,asof):
    base=root/"data"/"reference"
    obs=load(base/"observations");models=load(base/"models")
    status=base/"status.json"
    qc={s:sum(o["station"]==s and o["temp_qc"] for o in obs) for s in sorted({"LTAC","17130"}|{o["station"] for o in obs})}
    latest={s:max((o["date"] for o in obs if o["station"]==s and o["temp_qc"]),default=None) for s in qc}
    current=[m for m in models if m["point"]=="cankaya" and datetime.fromisoformat(m["retrieved_at"]).astimezone(TZ).date().isoformat()==asof]
    return {"status":json.loads(status.read_text()) if status.exists() else None,"quality_days":qc,"observations":[{"station":o["station"],"date":o["date"],"tmin":o["tmin"],"tmax":o["tmax"],"hour_bins":o["hour_bins"],"temp_qc":o["temp_qc"]} for o in obs if o["date"]<asof],"latest":latest,"current_models":current,"scores":evaluate(obs,models,asof),"observation_definition":"METAR sampled extrema; distinct reference station target, not Çankaya"}
