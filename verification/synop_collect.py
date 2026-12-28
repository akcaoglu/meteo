"""Three-hourly station reports (SYNOP): next-day temperatures and rain totals.

Primary source is NOAA's public telecommunication gateway, which keeps about
one day, so runs only read files changed since the last one. DWD Open Data is
the backup; it carries Esenboğa but not Ankara Bölge.

These days are provisional: they are scored until the hourly record arrives
and never enter the correction, because the instrument extremes in a report
are not the hourly samples the correction was trained on.
"""
import json,re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone,date
from urllib.request import Request,urlopen
from reference_collect import ROOT,TZ,write
UTC=timezone.utc
STATIONS={"17130":"17130","17128":"LTAC"}
NOAA="https://tgftp.nws.noaa.gov/SL.us008001/DF.an/DC.sflnd/DS.synop/"
DWD="https://opendata.dwd.de/weather/weather_reports/synoptic/international/"
HOURS={"1":6,"2":12,"3":18,"4":24,"5":1,"6":2,"7":3,"8":9,"9":15}
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}),timeout=40) as r:return r.read(3_000_000).decode("latin1")
def temperature(g):
    if not re.fullmatch(r"[12][01]\d{3}",g):return None
    v=int(g[2:])/10*(-1 if g[1]=="1" else 1)
    return v if -55<=v<=55 else None
def amount(code):
    if not re.fullmatch(r"\d{3}",code):return None
    n=int(code)
    return 0.0 if n==990 else (n-990)/10 if n>990 else float(n)
def decode(tokens,hour):
    """tokens: groups after the station number. Returns measured values only."""
    if len(tokens)<2 or tokens[0]=="NIL" or not re.fullmatch(r"[0-4/][0-9/]{4}",tokens[0]):return None
    cut=next((i for i,g in enumerate(tokens) if g in ("222","333","444","555") or g.startswith("222")),len(tokens))
    one=tokens[2:cut];three=[]
    if "333" in tokens:
        a=tokens.index("333")+1;three=tokens[a:next((i for i,g in enumerate(tokens) if i>=a and g in ("444","555")),len(tokens))]
    if one and one[0].startswith("00") and tokens[1].endswith("99"):one=one[1:]
    out={};last="0"
    for g in one:
        if len(g)!=5 or g[0]<last:break      # groups come in ascending order
        last=g[0]
        if g[0]=="1":out["temp"]=temperature(g)
        elif g[0]=="6":rain(out,g)
    for g in three:
        # Radiation groups may start with 1 or 2 again: only the leading ones count.
        if g[0]=="1" and "tx" not in out and "tn" not in out:out["tx"]=temperature(g)
        elif g[0]=="2" and "tn" not in out:out["tn"]=temperature(g)
        else:break
    if "rain_mm" not in out and tokens[0][0] in "02":
        for g in three:
            if re.fullmatch(r"6\d{4}",g):rain(out,g);break
    # Indicator 3: no rain fell, group left out. Indicator 4 means not reported.
    if tokens[0][0]=="3" and hour%6==0:out.update(rain_mm=0.0,rain_hours=12 if hour in (6,18) else 6)
    out={k:v for k,v in out.items() if v is not None}
    return out if "temp" in out else None
def rain(out,g):
    v=amount(g[1:4]);h=HOURS.get(g[4])
    if v is not None and h:out.update(rain_mm=v,rain_hours=h)
def parse(text,now,source):
    """{(station, UTC time): values}; a later bulletin in the file replaces an earlier one."""
    found={}
    for m in re.finditer(r"AAXX\s+(\d{2})(\d{2})[0-4/](.*?)(?=AAXX|\x03|\Z)",text,re.S):
        t=stamp(int(m[1]),int(m[2]),now)
        if t is None or t.hour%3:continue
        for part in m[3].split("=")[:-1]:
            g=part.split()
            if g and g[0] in STATIONS:
                v=decode(g[1:],t.hour)
                if v:found[(STATIONS[g[0]],t)]={**v,"source":source}
    return found
def stamp(day,hour,now):
    if hour>23:return None
    for back in range(0,4):
        d=(now-timedelta(days=back)).date()
        if d.day==day:
            t=datetime(d.year,d.month,d.day,hour,tzinfo=UTC)
            return t if t<=now else None
    return None
def many(base,names,now,source):
    found={};failed=0
    def body(n):
        for _ in range(2):
            try:return get(base+n)
            except Exception:pass
    with ThreadPoolExecutor(4) as pool:
        for text in pool.map(body,names):
            if text is None:failed+=1
            else:found.update(parse(text,now,source))
    return found,failed
def noaa(now,since):
    listing=get(NOAA);files=[]
    for n,when in re.findall(r'href="(sn\.\d{4}\.txt)"[^\n]*?(\d{2}-\w{3}-\d{4} \d{2}:\d{2}|\d{4}-\d{2}-\d{2} \d{2}:\d{2})',listing):
        t=None
        for f in ("%d-%b-%Y %H:%M","%Y-%m-%d %H:%M"):
            try:t=datetime.strptime(when,f).replace(tzinfo=UTC)
            except ValueError:pass
        files.append((t,n))
    if not files:raise ValueError("unexpected listing")
    # Oldest first, so that corrected bulletins win. Five minutes of overlap.
    names=[n for t,n in sorted(files,key=lambda x:(x[0] or now,x[1])) if t is None or since is None or t>=since-timedelta(minutes=5)]
    return many(NOAA,names,now,"NOAA")
def dwd(now,hours):
    """Only bulletins issued within an hour after the missing report times."""
    names=[]
    for n,s in sorted(set(re.findall(r'href="(gda01-synop-(\d{12})\.txt)"',get(DWD)))):
        t=datetime.strptime(s,"%Y%m%d%H%M").replace(tzinfo=UTC)
        if any(timedelta(0)<=t-h<=timedelta(hours=1) for h in hours):names.append(n)
    return many(DWD,names,now,"DWD")
def load(root,station):
    out={}
    for p in sorted((root/"data/reference/synop/reports"/station).glob("*.json")):
        for t,v in json.loads(p.read_text())["reports"].items():out[datetime.fromisoformat(t)]=v
    return out
def store(root,found):
    new=0
    for (station,t),v in found.items():
        path=root/"data/reference/synop/reports"/station/(t.date().isoformat()+".json")
        doc=json.loads(path.read_text()) if path.exists() else {"schema":1,"station":station,"date_utc":t.date().isoformat(),"reports":{}}
        old=doc["reports"].get(t.isoformat())
        if old==v or old and v["source"]=="DWD":continue
        doc["reports"][t.isoformat()]=v;doc["reports"]=dict(sorted(doc["reports"].items()));write(path,doc,compact=True);new+=1
    return new
def total(reports,end,hours):
    """Measured rain in the period, from the longest reports that tile it exactly."""
    if hours==0:return 0.0
    r=reports.get(end,{});h=r.get("rain_hours")
    if h and h<=hours:
        rest=total(reports,end-timedelta(hours=h),hours-h)
        return None if rest is None else round(rest+r["rain_mm"],1)
    return None
def day_values(reports,d):
    """Local day from its three-hourly reports; rain covers 21.00-21.00 local time."""
    start=datetime(d.year,d.month,d.day,tzinfo=TZ).astimezone(UTC)
    at=[reports.get(start+timedelta(hours=3*i)) for i in range(8)]
    out={"tmin":None,"tmax":None,"temp_qc":False,"rain_mm":None,"rain_qc":False}
    morning=at[3];evening=at[7]              # 09.00 and 21.00 local
    # 12.00 and 15.00 may be missing: the evening maximum covers 09.00-21.00.
    if all(r for i,r in enumerate(at) if i not in (4,5)) and "tx" in evening and "tn" in morning:
        t=[r["temp"] for r in at if r];out["tmax"]=max([evening["tx"],*t])
        # The reported minimum also covers 21.00-24.00 of the evening before.
        # It is used only if the night went on cooling after midnight.
        out["tmin"]=min([*t,morning["tn"]] if min(t[1:4])<=t[0] else t)
        out["temp_qc"]=out["tmin"]<=out["tmax"]
    mm=total(reports,start+timedelta(hours=21),24)
    if mm is not None:out.update(rain_mm=mm,rain_qc=True)
    return out
def days(root,now):
    n=0
    for station in STATIONS.values():
        reports=load(root,station)
        for d in sorted({t.astimezone(TZ).date() for t in reports}):
            if d>=now.astimezone(TZ).date():continue
            v=day_values(reports,d)
            if not (v["temp_qc"] or v["rain_qc"]):continue
            path=root/"data/reference/synop/days"/station/(d.isoformat()+".json")
            old=json.loads(path.read_text()) if path.exists() else None
            if old and all(old[k]==v[k] for k in v):continue
            write(path,{"schema":1,"station":station,"date":d.isoformat(),"available_at":now.astimezone(TZ).isoformat(),"kind":"provisional_synop_day","rain_window":"21.00-21.00 Europe/Istanbul",**v});n+=1
    return n
def main():
    now=datetime.now(UTC);path=ROOT/"data/reference/synop/status.json"
    old=json.loads(path.read_text()) if path.exists() else {}
    since=datetime.fromisoformat(old["noaa_until"]) if old.get("noaa_until") else None
    status={"checked_at":now.isoformat(),"noaa_until":old.get("noaa_until"),"sources":[]}
    try:
        found,failed=noaa(now,since);n=store(ROOT,found)
        if not failed:status["noaa_until"]=now.isoformat()
        status["sources"].append({"source":"NOAA SYNOP","status":"available" if not failed else "partial","new":n})
    except Exception as e:status["sources"].append({"source":"NOAA SYNOP","status":"failed","error_type":type(e).__name__})
    have=load(ROOT,"LTAC");slot=now.replace(minute=0,second=0,microsecond=0);slot-=timedelta(hours=slot.hour%3)
    missing=[t for t in (slot-timedelta(hours=3*i) for i in range(8)) if t not in have and now-t>timedelta(hours=1)]
    if missing:
        try:
            found,failed=dwd(now,missing);n=store(ROOT,{k:v for k,v in found.items() if k[1] in missing or k[0]!="LTAC"})
            status["sources"].append({"source":"DWD SYNOP","status":"available" if not failed else "partial","new":n})
        except Exception as e:status["sources"].append({"source":"DWD SYNOP","status":"failed","error_type":type(e).__name__})
    status["latest"]={s:max(load(ROOT,s),default=None) for s in STATIONS.values()}
    status["latest"]={s:t.isoformat() if t else None for s,t in status["latest"].items()}
    n=days(ROOT,now);write(path,status);print("SYNOP",json.dumps(status),"new days",n)
if __name__=="__main__":main()
