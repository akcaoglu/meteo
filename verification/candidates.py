"""Sources on trial: collected every day, compared, never used in a forecast.

No public archive of these forecasts exists, so evidence has to be gathered
first. Usage: `candidates.py` stores today's values, `candidates.py report`
compares them with the running system on the same days.
"""
import io,json,re,statistics as st,sys,zipfile
from collections import defaultdict
from datetime import datetime,timedelta,timezone,date
from urllib.request import Request,urlopen
from reference_collect import ROOT,TZ,TARGETS,ISSUE_HOUR,get,normalize_ensemble,write
from build import RAIN_MM,station_obs
STATIONS=("17130","LTAC")
ENSEMBLES={"ECMWF AIFS ENS":"ecmwf_aifs025_ensemble","NOAA AIGEFS":"ncep_aigefs025","CMC GEPS":"gem_global"}
MOSMIX="https://opendata.dwd.de/weather/local_forecasts/mos/MOSMIX_L/single_stations/17128/kml/MOSMIX_L_LATEST_17128.kmz"
MIN_DAYS=60;MIN_RAIN_DAYS=15
def share(values,test):return round(sum(map(test,values))/len(values),3) if len(values)>=10 else None
def ensemble_days(name,point,now):
    lat,lon,elev=TARGETS[point]
    p={"latitude":lat,"longitude":lon,"elevation":elev,"timezone":"Europe/Istanbul","forecast_days":8,"daily":"temperature_2m_min,temperature_2m_max,precipitation_sum","models":ENSEMBLES[name]}
    rows=normalize_ensemble(json.loads(get("https://ensemble-api.open-meteo.com/v1/ensemble",p)),now.date(),point,now)
    return [{"date":r["date"],"lead":r["lead"],"tmin":round(st.median(r["tmin"]),1) if r["tmin"] else None,"tmax":round(st.median(r["tmax"]),1) if r["tmax"] else None,"rain_probability":share(r["rain_mm"],lambda x:x>=RAIN_MM)} for r in rows if r["lead"]]
def mosmix_days(kml,today):
    """Local-day extremes of the hourly temperature; days with 24 hours only."""
    times=[datetime.fromisoformat(t.replace("Z","+00:00")) for t in re.findall(r"<dwd:TimeStep>(.*?)</dwd:TimeStep>",kml)]
    def series(name):
        m=re.search(rf'elementName="{name}">\s*<dwd:value>(.*?)</dwd:value>',kml,re.S)
        v=[None if x=="-" else float(x) for x in m[1].split()] if m else []
        return dict(zip(times,v)) if len(v)==len(times) else {}
    by=defaultdict(list);wet=series("Rd10")
    for t,v in series("TTT").items():
        if v is not None:by[t.astimezone(TZ).date()].append(v-273.15)
    out=[]
    for k in range(1,8):
        d=today+timedelta(days=k);v=by.get(d,[])
        # Rd10: chance of more than 1 mm in the 24 hours before 09.00 local time.
        p=wet.get(datetime(d.year,d.month,d.day,6,tzinfo=timezone.utc)+timedelta(days=1))
        if len(v)==24:out.append({"date":d.isoformat(),"lead":k,"tmin":round(min(v),1),"tmax":round(max(v),1),"rain_probability":None if p is None else round(p/100,2)})
    if not out:raise ValueError("no complete MOSMIX day")
    return out
def mosmix(now):
    with urlopen(Request(MOSMIX,headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}),timeout=40) as r:z=zipfile.ZipFile(io.BytesIO(r.read(5_000_000)))
    return mosmix_days(z.read(z.namelist()[0]).decode("latin1"),now.date())
def collect(now):
    if now.hour<ISSUE_HOUR:return
    for point in STATIONS:
        path=ROOT/"data/candidates"/now.date().isoformat()/(point+".json")
        doc=json.loads(path.read_text()) if path.exists() else {"schema":1,"point":point,"issued_date":now.date().isoformat(),"sources":{}}
        jobs={n:(lambda n=n:ensemble_days(n,point,now)) for n in ENSEMBLES}
        if point=="LTAC":jobs["DWD MOSMIX"]=lambda:mosmix(now)
        for name,job in jobs.items():
            if name in doc["sources"]:continue
            try:doc["sources"][name]={"retrieved_at":datetime.now(TZ).isoformat(),"days":job()}
            except Exception as e:print("Candidate",name,point,type(e).__name__)
        if doc["sources"]:write(path,doc,compact=True)
        print("Candidates",point,sorted(doc["sources"]))
def report(root,asof):
    """Same station, lead and day for both sides; positive gain = candidate better."""
    out=[]
    for point in STATIONS:
        obs={o["date"]:o for o in station_obs(point,root) if o["date"]<asof};pairs=defaultdict(lambda:defaultdict(list));own={}
        for p in (root/"data/station_forecasts"/point).glob("*.json"):
            own[p.stem]={d["date"]:d for d in json.loads(p.read_text())["days"]}
        for p in sorted((root/"data/candidates").glob(f"*/{point}.json")):
            issue=p.parent.name
            for name,s in json.loads(p.read_text())["sources"].items():
                for d in s["days"]:
                    o=obs.get(d["date"]);f=own.get(issue,{}).get(d["date"])
                    if not o or not f:continue
                    if o["rain_qc"] and None not in (d["rain_probability"],f.get("rain_probability")):
                        y=o["rain_mm"]>=RAIN_MM;pairs[name]["rain"].append((d["date"],(d["rain_probability"]-y)**2,(f["rain_probability"]-y)**2,y))
                    if name=="DWD MOSMIX" and o["temp_qc"] and None not in (f.get("tmin"),f.get("tmax")):
                        for k in ("tmin","tmax"):pairs[name]["temperature"].append((d["date"],abs(d[k]-o[k]),abs(f[k]-o[k]),False))
        for name in [*ENSEMBLES,*(["DWD MOSMIX"] if point=="LTAC" else [])]:
            for kind in ("rain","temperature") if name=="DWD MOSMIX" else ("rain",):
                r=pairs[name][kind];n=len({x[0] for x in r});events=len({x[0] for x in r if x[3]});a=st.mean(x[1] for x in r) if r else None;b=st.mean(x[2] for x in r) if r else None
                enough=n>=MIN_DAYS and (kind!="rain" or events>=MIN_RAIN_DAYS)
                out.append({"station":point,"source":name,"kind":kind,"days":n,"rain_days":events if kind=="rain" else None,"candidate":None if a is None else round(a,4),"current":None if b is None else round(b,4),"gain":round(1-a/b,4) if b else None,"enough":enough})
    return {"asof":asof,"min_days":MIN_DAYS,"min_rain_days":MIN_RAIN_DAYS,"rows":out}
def main():
    now=datetime.now(TZ)
    if sys.argv[1:]==["report"]:write(ROOT/"data/candidates/report.json",report(ROOT,now.date().isoformat()))
    else:collect(now)
if __name__=="__main__":main()
