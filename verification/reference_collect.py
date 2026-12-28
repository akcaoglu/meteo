"""Public reference network and prospective model snapshots."""
import csv, io, json, math, statistics, time
from collections import defaultdict
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from quality import despike
ROOT=Path(__file__).resolve().parents[1]
TZ=ZoneInfo("Europe/Istanbul")
UTC=timezone.utc
STATIONS={"LTAC":(40.1281,32.9951,949)}
TARGETS={"cankaya":(39.90,32.85,None),"17130":(39.95,32.8833,891),**STATIONS} # public district point and two measured stations
MODELS={"ECMWF IFS":"ecmwf_ifs025","ECMWF AIFS":"ecmwf_aifs025_single","NOAA GFS":"gfs_seamless","DWD ICON":"icon_seamless","CMC GEM":"gem_seamless","UKMO":"ukmo_seamless"}
ENSEMBLES={"ECMWF IFS":"ecmwf_ifs025","NOAA GEFS":"gfs025","DWD ICON-EPS":"icon_global"}
# Forecasts are issued once a day; runs that GitHub starts at night wait.
ISSUE_HOUR=5
# Optional daily variables: API name -> (field, unit, lowest, highest)
EXTRA={"snowfall_sum":("snow_cm","cm",0,300),"wind_speed_10m_max":("wind_kmh","km/h",0,300),"wind_gusts_10m_max":("gust_kmh","km/h",0,400),"wind_direction_10m_dominant":("wind_deg","°",0,360),"cloud_cover_mean":("cloud","%",0,100)}
IEM="https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
OM="https://open-meteo.com/"
OM_API="https://api.open-meteo.com/v1/forecast"
MIN_HOURS=20;MAX_GAP=3.0 # daily temperature coverage, see data/README.md
def get(url,params):
    request=Request(url+"?"+urlencode(params,doseq=True),headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"})
    for attempt in range(3):
        try:
            with urlopen(request,timeout=40) as r:
                return r.read(12_000_000).decode("utf-8-sig")
        except HTTPError as e:
            if e.code<500 and e.code!=429 or attempt==2:raise
        except (URLError,TimeoutError):
            if attempt==2:raise
        time.sleep(4*(attempt+1))
def number(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (ValueError,TypeError):return None
def parse_iem(body,station,asof):
    # UTC archive; report types 3/4; exact duplicate reports are not separate samples.
    clean="\n".join(line for line in body.splitlines() if not line.startswith("#"))
    reader=csv.DictReader(io.StringIO(clean))
    if not {"station","valid","tmpc"}.issubset(reader.fieldnames or []):raise ValueError("unexpected IEM schema")
    bytime=defaultdict(set)
    for r in reader:
        if r["station"]!=station:continue
        try:t=datetime.strptime(r["valid"],"%Y-%m-%d %H:%M").replace(tzinfo=UTC)
        except ValueError:continue
        temp=number(r["tmpc"])
        if t<=asof and temp is not None and -55<=temp<=55:bytime[t].add(temp)
    # Disagreeing duplicate temperature for one timestamp is not resolved arbitrarily.
    return [(t,next(iter(v))) for t,v in sorted(bytime.items()) if len(v)==1]
def daily(rows,station,asof):
    rows=despike(sorted(rows))
    groups=defaultdict(list)
    for t,v in rows:
        local=t.astimezone(TZ)
        if local.date()<asof.astimezone(TZ).date():groups[local.date()].append((local,v))
    out=[]
    for d,a in sorted(groups.items()):
        start=datetime.combine(d,datetime.min.time(),TZ);end=start+timedelta(days=1)
        times=[start]+[t for t,_ in a]+[end]
        gap=max((y-x).total_seconds()/3600 for x,y in zip(times,times[1:]))
        bins=len({t.hour for t,_ in a})
        # Sampled extrema only, not continuous instrument min/max.
        qc=bins>=MIN_HOURS and gap<=MAX_GAP
        out.append({"schema":1,"station":station,"date":d.isoformat(),"available_at":asof.isoformat(),"source":"Iowa Environmental Mesonet / METAR","source_url":"https://mesonet.agron.iastate.edu/request/download.phtml?network=TR__ASOS","kind":"sampled_temperature_extrema","count":len(a),"hour_bins":bins,"max_gap_hours":round(gap,3),"temp_qc":qc,"tmin":min(v for _,v in a) if qc else None,"tmax":max(v for _,v in a) if qc else None})
    return out
def archive(station,asof,days):
    end=asof.astimezone(UTC).date()+timedelta(days=1);start=end-timedelta(days=days+2)
    params={"station":station,"data":"tmpc","year1":start.year,"month1":start.month,"day1":start.day,"year2":end.year,"month2":end.month,"day2":end.day,"tz":"Etc/UTC","format":"onlycomma","latlon":"no","elev":"no","missing":"M","trace":"T","direct":"no","report_type":[3,4]}
    return daily(parse_iem(get(IEM,params),station,asof),station,asof)
def awc(station,asof):
    raw=json.loads(get("https://aviationweather.gov/api/data/metar",{"ids":station,"format":"json","hours":96}))
    if not isinstance(raw,list):raise ValueError("unexpected METAR format")
    bytime=defaultdict(set)
    for r in raw:
        if r.get("icaoId")!=station:continue
        value=number(r.get("temp"));epoch=number(r.get("obsTime"))
        if epoch is None or value is None or not -55<=value<=55:continue
        try:t=datetime.fromtimestamp(epoch,UTC)
        except (ValueError,OverflowError,OSError):continue
        if t<=asof:bytime[t].add(value)
    rows=daily([(t,next(iter(v))) for t,v in sorted(bytime.items()) if len(v)==1],station,asof)
    for r in rows:
        r["source"]="NOAA Aviation Weather Center / METAR"
        r["source_url"]="https://aviationweather.gov/data/api/"
    return rows

def normalize_model(raw,day,model,point,asof):
    if raw.get("timezone")!="Europe/Istanbul" or raw.get("utc_offset_seconds")!=10800:raise ValueError("timezone mismatch")
    units=raw["daily_units"]
    if units["temperature_2m_min"]!="°C" or units["temperature_2m_max"]!="°C" or units["precipitation_sum"]!="mm":raise ValueError("unit mismatch")
    d=raw["daily"]; index={s:i for i,s in enumerate(d["time"])}
    days=[]
    for k in range(0,8): # lead 0 = today, shown but never scored
        valid=(day+timedelta(days=k)).isoformat();i=index.get(valid)
        def at(f):
            return number(d[f][i]) if i is not None else None
        lo,hi,rain=at("temperature_2m_min"),at("temperature_2m_max"),at("precipitation_sum")
        if lo is not None and hi is not None and lo>hi:lo=hi=None
        row={"date":valid,"lead":k,"tmin":lo,"tmax":hi,"rain_mm":rain if rain is not None and rain>=0 else None}
        for api,(field,unit,low,high) in EXTRA.items():
            v=at(api) if api in d and units.get(api)==unit else None
            row[field]=v if v is not None and low<=v<=high else None
        days.append(row)
    if not any(x["tmin"] is not None and x["tmax"] is not None for x in days):raise ValueError("empty forecast")
    return {"model":model,"point":point,"retrieved_at":asof.isoformat(),"run_initialized_at":None,"kind":"prospective_live_api_snapshot","source_url":"https://open-meteo.com/","days":days}
def snapshot(model,point,asof):
    code=MODELS[model];lat,lon,elev=TARGETS[point]
    params={"latitude":lat,"longitude":lon,"timezone":"Europe/Istanbul","forecast_days":8,"daily":",".join(["temperature_2m_min","temperature_2m_max","precipitation_sum",*EXTRA]),"models":code}
    if elev is not None:params["elevation"]=elev
    raw=json.loads(get(OM_API,params))
    retrieved=datetime.now(TZ)
    if retrieved.date()!=asof.date():raise ValueError("publication day changed")
    return normalize_model(raw,asof.date(),model,point,retrieved)
def normalize_ensemble(raw,day,point,asof):
    """Members of each day, kept so that event shares can be recomputed."""
    if raw.get("utc_offset_seconds")!=10800:raise ValueError("timezone mismatch")
    d=raw["daily"];index={s:i for i,s in enumerate(d["time"])};days=[]
    def members(name,i,low,high):
        out=[number(v[i]) for k,v in sorted(d.items()) if k==name or k.startswith(name+"_member")]
        return [round(x,1) for x in out if x is not None and low<=x<=high]
    for k in range(0,8):
        valid=(day+timedelta(days=k)).isoformat();i=index.get(valid)
        if i is None:continue
        row={"date":valid,"lead":k,"tmin":members("temperature_2m_min",i,-55,55),"tmax":members("temperature_2m_max",i,-55,55),"rain_mm":members("precipitation_sum",i,0,500)}
        if row["tmin"] or row["rain_mm"]:days.append(row)
    if not days:raise ValueError("empty ensemble")
    return days
def ensemble(point,asof):
    lat,lon,elev=TARGETS[point];models={}
    for name,code in ENSEMBLES.items():
        params={"latitude":lat,"longitude":lon,"timezone":"Europe/Istanbul","forecast_days":8,"daily":"temperature_2m_min,temperature_2m_max,precipitation_sum","models":code}
        if elev is not None:params["elevation"]=elev
        try:models[name]=normalize_ensemble(json.loads(get("https://ensemble-api.open-meteo.com/v1/ensemble",params)),asof.date(),point,asof)
        except Exception as e:print("Ensemble",name,point,type(e).__name__)
    if not models:raise ValueError("no ensemble")
    return {"point":point,"retrieved_at":datetime.now(TZ).isoformat(),"source_url":"https://open-meteo.com/en/docs/ensemble-api","models":models}
def write(path,value,compact=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,allow_nan=False,**({"separators":(",",":")} if compact else {"indent":2}))+"\n",encoding="utf-8")
def main():
    now=datetime.now(TZ);day=now.date().isoformat(); base=ROOT/"data"/"reference"
    states=[]
    for model in MODELS if now.hour>=ISSUE_HOUR else ():
        for point in TARGETS:
            path=base/"models"/day/(MODELS[model]+"-"+point+".json")
            if path.exists():
                states.append({"source":model+" "+point,"status":"retained"});continue
            try:
                r=snapshot(model,point,now);write(path,r);states.append({"source":model+" "+point,"status":"available","days":sum(d["tmin"] is not None and d["tmax"] is not None for d in r["days"])})
            except Exception as e:states.append({"source":model+" "+point,"status":"failed","error_type":type(e).__name__})
    for point in TARGETS if now.hour>=ISSUE_HOUR else ():
        path=base/"ensembles"/day/(point+".json")
        if path.exists():states.append({"source":"Ensemble "+point,"status":"retained"});continue
        try:
            r=ensemble(point,now);write(path,r,compact=True);states.append({"source":"Ensemble "+point,"status":"available","days":len(r["models"])})
        except Exception as e:states.append({"source":"Ensemble "+point,"status":"failed","error_type":type(e).__name__})
    for station in STATIONS:
        try:
            rows=archive(station,now,30); new=0
            for r in rows:
                path=base/"observations"/station/(r["date"]+".json")
                if path.exists():
                    old=json.loads(path.read_text())
                    # Keep first accepted version; fill missing days, never overwrite accepted extrema.
                    if old.get("temp_qc") or old["hour_bins"]>=r["hour_bins"] and not r["temp_qc"]:continue
                write(path,r);new+=1
            states.append({"source":"IEM "+station,"status":"available" if rows else "empty","days":len(rows),"qc_days":sum(r["temp_qc"] for r in rows),"new_or_improved":new})
        except Exception as e:states.append({"source":"IEM "+station,"status":"failed","error_type":type(e).__name__})
        try:
            recent=awc(station,now); new=0
            for r in recent:
                path=base/"observations"/station/(r["date"]+".json")
                if path.exists():
                    old=json.loads(path.read_text())
                    if old.get("temp_qc") or old["hour_bins"]>=r["hour_bins"] and not r["temp_qc"]:continue
                write(path,r);new+=1
            states.append({"source":"AWC "+station,"status":"available" if recent else "empty","days":len(recent),"qc_days":sum(r["temp_qc"] for r in recent),"new_or_improved":new})
        except Exception as e:states.append({"source":"AWC "+station,"status":"failed","error_type":type(e).__name__})
    write(base/"status.json",{"checked_at":datetime.now(TZ).isoformat(),"sources":states})
    print(json.dumps(states,ensure_ascii=False))
if __name__=="__main__":main()
