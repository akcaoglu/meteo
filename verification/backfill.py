"""Build the retrospective test set: archived model runs + measured extremes.

Kept apart from live forecasts and live scores. Model values come from the
Open-Meteo Previous Runs archive (what each model really predicted N days
earlier), observations from NOAA GHCNh (17130) and IEM METAR (LTAC).
"""
import csv,io,json,sys,time
from collections import defaultdict
from datetime import datetime,timedelta,timezone,date
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from pathlib import Path
from zoneinfo import ZoneInfo
from quality import despike
ROOT=Path(__file__).resolve().parents[1]
TZ=ZoneInfo("Europe/Istanbul");UTC=timezone.utc
START=date(2024,2,1)
POINTS={"17130":(39.95,32.8833,891),"LTAC":(40.1281,32.9951,949)}
MODELS={"ECMWF IFS":"ecmwf_ifs025","ECMWF AIFS":"ecmwf_aifs025_single","NOAA GFS":"gfs_seamless","DWD ICON":"icon_seamless","CMC GEM":"gem_seamless","UKMO":"ukmo_seamless"}
FIELDS=("tmin","tmax")
# Same coverage rule as the public data contract for daily temperature.
MIN_HOURS=20;MAX_GAP=3.0
def fetch(url,params=None,timeout=180,tries=4):
    if params:url+="?"+urlencode(params,doseq=True)
    for i in range(tries):
        try:
            with urlopen(Request(url,headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}),timeout=timeout) as r:return r.read()
        except Exception as e:
            print("retry",type(e).__name__,getattr(e,"code",""),url[:90]);last=e;time.sleep(15*(i+1))
    raise last
def ghcnh_rows(station,year):
    body=fetch(f"https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/{year}/psv/GHCNh_TUM000{station}_{year}.psv").decode("latin1")
    for r in csv.DictReader(io.StringIO(body),delimiter="|"):
        if (r.get("temperature_Quality_Code") or "").strip() not in {"","0","1","4","5"}:continue
        try:yield datetime.fromisoformat(r["DATE"]).replace(tzinfo=UTC),float(r["temperature"])
        except (ValueError,TypeError):continue
def metar_rows(station,start,end):
    p={"station":station,"data":"tmpc","year1":start.year,"month1":start.month,"day1":start.day,"year2":end.year,"month2":end.month,"day2":end.day,"tz":"Etc/UTC","format":"onlycomma","latlon":"no","elev":"no","missing":"M","trace":"T","direct":"no","report_type":[3,4]}
    for r in csv.DictReader(io.StringIO(fetch("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py",p).decode())):
        try:yield datetime.strptime(r["valid"],"%Y-%m-%d %H:%M").replace(tzinfo=UTC),float(r["tmpc"])
        except ValueError:continue
def extremes(rows):
    days=defaultdict(dict)
    unique={t:v for t,v in rows if -55<=v<=55}
    for t,v in despike(sorted(unique.items())):
        if -55<=v<=55:
            local=t.astimezone(TZ);days[local.date()].setdefault(local,v)
    out={}
    for d,a in days.items():
        start=datetime.combine(d,datetime.min.time(),TZ);ts=[start]+sorted(a)+[start+timedelta(days=1)]
        gap=max((y-x).total_seconds()/3600 for x,y in zip(ts,ts[1:]))
        if len({t.hour for t in a})>=MIN_HOURS and gap<=MAX_GAP:out[d.isoformat()]=(min(a.values()),max(a.values()))
    return out
def stored(point):
    """Model values already archived: past runs never change."""
    path=ROOT/"data/backtest"/(point+".csv");out=defaultdict(lambda:defaultdict(dict))
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                for c,v in r.items():
                    if v and c.endswith("|tmin") and r[c[:-4]+"tmax"]:
                        m,k,_=c.split("|");out[m][r["date"]][int(k)]=(float(v),float(r[c[:-4]+"tmax"]))
    return out
def model_days(code,point,end,known):
    lat,lon,elev=POINTS[point];out=defaultdict(dict)
    for d,v in known.items():out[d].update(v)
    names=[f"temperature_2m_previous_day{k}" for k in range(1,8)]
    a=max(START,date.fromisoformat(max(known))-timedelta(days=45)) if known else START
    while a<=end:
        b=min(a+timedelta(days=360),end)
        h=json.loads(fetch("https://previous-runs-api.open-meteo.com/v1/forecast",{"latitude":lat,"longitude":lon,"elevation":elev,"timezone":"Europe/Istanbul","start_date":a.isoformat(),"end_date":b.isoformat(),"hourly":",".join(names),"models":code}))["hourly"]
        for k,n in enumerate(names,1):
            by=defaultdict(list)
            for t,v in zip(h["time"],h.get(n) or []):
                if v is not None:by[t[:10]].append(v)
            for d,v in by.items():
                if len(v)==24:out[d][k]=(min(v),max(v))
        a=b+timedelta(days=1);time.sleep(2)
    return out
def main():
    end=datetime.now(TZ).date()-timedelta(days=1)
    for point in POINTS:
        if point=="LTAC":rows=list(metar_rows(point,START-timedelta(days=1),end+timedelta(days=1)))
        else:rows=[r for y in range(START.year,end.year+1) for r in ghcnh_rows(point,y)]
        obs=extremes(rows);models={};known=stored(point)
        for name,code in MODELS.items():
            try:models[name]=model_days(code,point,end,known.get(name,{}))
            except Exception as e:raise SystemExit(f"{name}: {type(e).__name__}; previous set kept")
        path=ROOT/"data/backtest"/(point+".csv");path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(["date","obs_tmin","obs_tmax"]+[f"{m}|{k}|{x}" for m in models for k in range(1,8) for x in FIELDS])
            d=START
            while d<=end:
                s=d.isoformat();o=obs.get(s,("",""));row=[s,*o]
                for m in models:
                    for k in range(1,8):row+=models[m].get(s,{}).get(k,("",""))
                w.writerow(row);d+=timedelta(days=1)
        print(point,"observed days",len(obs),{m:len(v) for m,v in models.items()})
if __name__=="__main__":main()
