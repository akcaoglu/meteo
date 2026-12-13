"""Optional private, authorized local packet feed; public output is derived only.
The feed must return epoch-prefixed TNC2 text, never model estimates.
No source identifiers, raw packets or private URLs are written or logged.
"""
import os,json,re
from datetime import datetime,timedelta,timezone
from urllib.parse import urlsplit
from urllib.request import Request,urlopen
from collections import defaultdict
from reference_collect import ROOT,TZ,write,daily
from aprs_weather import read_series
UTC=timezone.utc
def summarize(lines,call,now):
    prefix=re.compile(r"^\s*\d{10}:\s*"+re.escape(call)+r">",re.I)
    rows=read_series([line for line in lines if prefix.match(line)],now)
    groups=defaultdict(list)
    for r in rows:
        if not r["time_ok"] or r["temp_c"] is None or not -55<=r["temp_c"]<=55:continue
        t=datetime.fromisoformat(r["measured_at"])
        if t<=now:groups[t].append(r)
    accepted=[]
    for t,g in sorted(groups.items()):
        if len({x["temp_c"] for x in g})==1:accepted.append((t,g[0]))
    observations=daily([(t,r["temp_c"]) for t,r in accepted],"A",now)
    latest=None
    if accepted:
        t,r=accepted[-1]
        if now-t<=timedelta(minutes=90):
            latest={"kind":"station_observation","station":"local","source":"local","time_verified":True,"observed_at":t.isoformat(),"temperature_c":r["temp_c"],"humidity_percent":r["humidity"],"wind_kmh":r["wind_kmh"],"condition":None}
    return observations,latest
def main():
    now=datetime.now(TZ)
    url=os.getenv("METEO_LOCAL_FEED","");call=os.getenv("METEO_LOCAL_CALL","")
    status={"checked_at":now.isoformat(),"status":"not_configured","accepted_days":0}
    if not url or not call or os.getenv("METEO_LOCAL_REUSE_OK","")!="yes":
        write(ROOT/"data/live/local_status.json",status);return
    try:
        if urlsplit(url).scheme!="https" or not re.fullmatch(r"[A-Z0-9]{3,7}(?:-\d{1,2})?",call,re.I):raise ValueError("configuration")
        req=Request(url,headers={"User-Agent":"METEO amateur research"})
        with urlopen(req,timeout=25) as r:body=r.read(8_000_000).decode("utf-8")
        days,latest=summarize(body.splitlines(),call,now)
        for d in days:
            if not d["temp_qc"]:continue
            p=ROOT/"data/observations"/(d["date"]+".json")
            if p.exists() and json.loads(p.read_text()).get("temp_qc"):continue
            out={"schema":1,"target":"cankaya","source_code":"A","date":d["date"],"available_at":now.isoformat(),"temp_qc":True,"rain_qc":False,"wind_qc":False,"hour_bins":d["hour_bins"],"max_gap_hours":d["max_gap_hours"],"tmin":d["tmin"],"tmax":d["tmax"],"rain_mm":None,"wind_kmh":None,"rain_complete":False,"wind_complete":False}
            write(p,out);status["accepted_days"]+=1
        if latest:write(ROOT/"data/live/local.json",{"schema":1,"observations":[latest]})
        status["status"]="available" if latest or status["accepted_days"] else "no_verified_measurements"
    except Exception as e:status["status"]="failed";status["error_type"]=type(e).__name__
    write(ROOT/"data/live/local_status.json",status)
if __name__=="__main__":main()
