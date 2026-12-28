"""Ankara station discovery and measured hourly observations; no model fill.
Meteostat CC BY 4.0; NOAA METAR / IEM. Station identity, timestamp and
per-parameter provenance preserved. Bounding box is a regional search,
not an administrative boundary. Never infer a district from a nearby station.
"""
import csv,gzip,io,json,math,statistics
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from quality import despike
from reference_collect import ROOT,TZ,number,write,get,IEM,MIN_HOURS,MAX_GAP
UTC=timezone.utc
# Known public station identifiers, not a claim of active measurements.
KNOWN={"17130":"Ankara Bölge / Keçiören","17128":"Esenboğa","17129":"Etimesgut","17127":"Akıncı / Kahramankazan","17131":"Güvercinlik / Yenimahalle","17134":"Gölbaşı","17137":"Elmadağ Radar","18045":"Ayaş","17729":"Bala","17680":"Beypazarı","17715":"Elmadağ","17733":"Haymana","18001":"Keçiören deneme","17725":"MGM Genel Müdürlük / Keçiören","17664":"Kızılcahamam","17679":"Nallıhan","17728":"Polatlı","17651":"Polatlı TİGEM","17731":"Şereflikoçhisar"}
NEARBY={"17070":"Bolu","17072":"Düzce","17080":"Çankırı","17118":"Sivrihisar","17135":"Kırıkkale","17160":"Kırşehir","17190":"Afyon","17191":"Cihanbeyli","17194":"Kapadokya"}
AIRPORT={"17128":"LTAC","17129":"LTAD","17127":"LTAE","17131":"LTAB"}
# Public station network.
DISTRICTS=["Akyurt","Altındağ","Ayaş","Bala","Beypazarı","Çamlıdere","Çankaya","Çubuk","Elmadağ","Etimesgut","Evren","Gölbaşı","Güdül","Haymana","Kahramankazan","Kalecik","Keçiören","Kızılcahamam","Mamak","Nallıhan","Polatlı","Pursaklar","Sincan","Şereflikoçhisar","Yenimahalle"]
ALLOWED={"metar","gsa_synop","dwd_poi","ghcnh","isd_lite","dwd_hourly","gsa_hourly","eccc_hourly"}
LIMITS={"temp":(-55,55),"rhum":(0,100),"dwpt":(-90,55),"wspd":(0,300),"wpgt":(0,400),"wdir":(0,360),"pres":(800,1100),"prcp":(0,300),"snwd":(0,3000),"tsun":(0,60),"cldc":(0,100),"vsby":(0,200000)}
def download(url,limit=12000000):
    with urlopen(Request(url,headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}),timeout=20) as r:
        body=r.read(limit+1)
        if len(body)>limit:raise ValueError("size limit")
        return body
def find_stations():
    # NOAA station history independent of MGM website reuse restrictions.
    body=download("https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv",16000000).decode("utf-8-sig")
    rows={}
    for r in csv.DictReader(io.StringIO(body)):
        lat,lon,elev=map(number,(r.get("LAT"),r.get("LON"),r.get("ELEV(M)")))
        code=(r.get("USAF") or "")[:5]
        if r.get("CTRY")!="TU" or lat is None or lon is None:continue
        if not (38.6<=lat<=41.1 and 30.6<=lon<=34.6):continue
        if not code.isdigit() or r.get("USAF","").endswith("9"):continue
        if code not in KNOWN and (r.get("END") or "")<"20200101":continue
        key=AIRPORT.get(code,code)
        row={"id":key,"wmo":code,"name":KNOWN.get(code) or NEARBY.get(code) or r.get("STATION NAME") or code,"latitude":lat,"longitude":lon,"elevation":elev if elev is not None and 0<=elev<=3000 else None,"icao":r.get("ICAO") or AIRPORT.get(code),"metadata_source":"NOAA ISD station history","metadata_end":r.get("END"),"scope":"Ankara public station" if code in KNOWN else "regional search candidate"}
        if key not in rows or row["metadata_end"]>rows[key]["metadata_end"]:rows[key]=row
    return rows
def ts(value):
    try:
        t=datetime.fromisoformat(value)
        return t.replace(tzinfo=UTC) if t.tzinfo is None else t.astimezone(UTC)
    except (TypeError,ValueError):return None
def parse_meteostat(body,now):
    reader=csv.DictReader(io.StringIO(body))
    # Accept exact documented names, including older tavg/tair aliases only
    # when the corresponding field has explicitly observational provenance.
    if not reader.fieldnames:raise ValueError("missing header")
    reader.fieldnames=[x.strip().lower() for x in reader.fieldnames]
    split={"year","month","day","hour"}<=set(reader.fieldnames) # current Meteostat layout
    if not (split or "time" in reader.fieldnames or "date" in reader.fieldnames):raise ValueError("missing time column")
    if not any(f+"_source" in reader.fieldnames for f in LIMITS):
        raise ValueError("missing parameter provenance")
    out=[]
    for r in reader:
        time="{}-{:0>2}-{:0>2}T{:0>2}:00:00".format(r["year"],r["month"],r["day"],r["hour"]) if split else r.get("time") or r.get("date")
        if not split and time and len(time)==10 and r.get("hour") is not None:time+="T"+r["hour"].zfill(2)+":00:00"
        t=ts(time)
        if t is None or not now-timedelta(days=45)<=t<=now:continue
        values={};sources={}
        for f,(lo,hi) in LIMITS.items():
            source=(r.get(f+"_source") or "").strip().lower()
            v=number(r.get(f))
            if source in ALLOWED and v is not None and lo<=v<=hi:values[f]=v;sources[f]="Meteostat/"+source
        if values:out.append({"time":t.isoformat(),"values":values,"sources":sources})
    return out
GHCNH="https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/{y}/psv/GHCNh_{id}_{y}.psv"
def parse_ghcnh(body,now):
    """NOAA GHCNh (successor of ISD): measured values that carry no failed check."""
    reader=csv.DictReader(io.StringIO(body),delimiter="|")
    if not {"DATE","temperature","temperature_Quality_Code"}.issubset(reader.fieldnames or []):raise ValueError("missing GHCNh fields")
    out=[]
    for r in reader:
        t=ts(r.get("DATE"))
        if t is None or not now-timedelta(days=45)<=t<=now:continue
        v={}
        for f,(column,scale) in {"temp":("temperature",1),"dwpt":("dew_point_temperature",1),"rhum":("relative_humidity",1),"wspd":("wind_speed",3.6),"wpgt":("wind_gust",3.6),"wdir":("wind_direction",1),"pres":("sea_level_pressure",1)}.items():
            x=number(r.get(column))
            if x is None or (r.get(column+"_Quality_Code") or "").strip() not in {"","0","1","4","5"}:continue
            x=round(x*scale,2)
            if LIMITS[f][0]<=x<=LIMITS[f][1]:v[f]=x
        if v:out.append({"time":t.isoformat(),"values":v,"sources":{f:"NOAA/GHCNh" for f in v}})
    return out
def parse_iem(body,now,station):
    reader=csv.DictReader(io.StringIO("\n".join(x for x in body.splitlines() if not x.startswith("#"))))
    if not {"station","valid","tmpc"}.issubset(reader.fieldnames or []):raise ValueError("IEM schema")
    out=[]
    for r in reader:
        t=ts(r.get("valid"))
        if r["station"]!=station or t is None or not now-timedelta(days=45)<=t<=now:continue
        values={}
        for f,c,scale in (("temp","tmpc",1),("dwpt","dwpc",1),("rhum","relh",1),("wspd","sknt",1.852),("wpgt","gust",1.852),("wdir","drct",1),("pres","mslp",1)):
            x=number(r.get(c))
            if x is not None and LIMITS[f][0]<=x*scale<=LIMITS[f][1]:values[f]=round(x*scale,2)
        if values:out.append({"time":t.isoformat(),"values":values,"sources":{f:"IEM/METAR" for f in values}})
    return out
def merge(rows):
    # Never fabricate values, never count repeated station reports twice.
    groups=defaultdict(lambda:defaultdict(list))
    for r in rows:
        t=ts(r["time"])
        for f,v in r["values"].items():groups[t][f].append((v,r["sources"][f]))
    result=[]
    for t,fields in sorted(groups.items()):
        v={};src={}
        for f,items in fields.items():
            # Preserve primary measured source; discard conflicts within that source.
            priority=lambda s:0 if s.startswith("IEM/") else 1 if s.startswith("NOAA/") else 2
            best=min(priority(s) for _,s in items);chosen=[(x,s) for x,s in items if priority(s)==best]
            if len({x for x,_ in chosen})==1:v[f]=chosen[0][0];src[f]=chosen[0][1]
        if v:result.append({"time":t.isoformat(),"values":v,"sources":src})
    return result
def summarize(rows,station,now):
    kept={t for t,_ in despike(sorted((ts(r["time"]),r["values"]["temp"]) for r in rows if "temp" in r["values"]))}
    groups=defaultdict(list)
    for r in rows:
        t=ts(r["time"]).astimezone(TZ)
        if t.date()<now.astimezone(TZ).date():groups[t.date()].append((t,r))
    out=[]
    for day,a in sorted(groups.items()):
        stats={}
        for f in LIMITS:
            series=[(t,r["values"][f],r["sources"][f]) for t,r in a if f in r["values"] and (f!="temp" or t.astimezone(UTC) in kept)]
            if not series:continue
            start=datetime.combine(day,datetime.min.time(),TZ)
            times=[start]+[t for t,_,_ in series]+[start+timedelta(days=1)]
            gap=max((y-x).total_seconds()/3600 for x,y in zip(times,times[1:]))
            bins=len({t.hour for t,_,_ in series});qc=bins>=MIN_HOURS and gap<=MAX_GAP
            values=[v for _,v,_ in series]
            item={"n":len(values),"hour_bins":bins,"max_gap_hours":round(gap,3),"qc":qc,"sources":sorted({s for _,_,s in series}),"min":min(values),"max":max(values)}
            # Mean only for scalar quantities, not wind directions; no
            # precipitation sum unless 24 unique explicit hourly intervals
            # ending on each local hour (midnight belongs to prior day).
            if f not in ("wdir","prcp"):item["sample_mean"]=round(statistics.mean(values),3)
            if f=="prcp":item["qc"]=False # intervals not uniformly documented
            stats[f]=item
        temp=stats.get("temp",{})
        out.append({"schema":1,"station":station,"date":day.isoformat(),"available_at":now.isoformat(),"source":"Meteostat / NOAA / IEM, per-parameter source tags","source_url":"https://meteostat.net/docs/license","kind":"sampled_temperature_extrema","count":temp.get("n",0),"hour_bins":temp.get("hour_bins",0),"max_gap_hours":temp.get("max_gap_hours",24),"temp_qc":bool(temp.get("qc")),"tmin":temp.get("min") if temp.get("qc") else None,"tmax":temp.get("max") if temp.get("qc") else None,"parameters":stats})
    return out
def parse_awc_raw(raw,now,station):
    if not isinstance(raw,list):raise ValueError("AWC expected JSON array")
    rows=[]
    for r in raw:
        if r.get("icaoId")!=station:continue
        stamp=number(r.get("obsTime"))
        if stamp is None:continue
        try:t=datetime.fromtimestamp(stamp,UTC)
        except (ValueError,OverflowError,OSError):continue
        if not now-timedelta(days=4)<=t<=now:continue
        fields={"temp":number(r.get("temp")),"dwpt":number(r.get("dewp")),"wspd":number(r.get("wspd")),"wpgt":number(r.get("wgst")),"wdir":number(r.get("wdir")),"pres":number(r.get("slp"))}
        for f in ("wspd","wpgt"):
            if fields[f] is not None:fields[f]=round(fields[f]*1.852,2)
        v={f:x for f,x in fields.items() if x is not None and LIMITS[f][0]<=x<=LIMITS[f][1]}
        if v:rows.append({"time":t.isoformat(),"values":v,"sources":{f:"NOAA/AWC METAR" for f in v}})
    return rows
def reason(e):
    # Public source names only, no URLs or private station details.
    if isinstance(e,ValueError):return str(e)[:120]
    return type(e).__name__+(f" {e.code}" if isinstance(e,HTTPError) else "")
def ghcnd(meta,now):
    # Separate published daily summaries: reporting-day convention not
    # established as Istanbul civil day, so never feed main scores.
    id="TUM000"+meta["wmo"]
    url="https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/"+id+".dly"
    lines=download(url).decode("ascii").splitlines()
    allowed={"TMIN":.1,"TMAX":.1,"TAVG":.1,"PRCP":.1,"SNWD":1,"SNOW":1,"AWND":.36}
    result=defaultdict(dict)
    for line in lines:
        if len(line)<269 or line[:11]!=id or line[17:21] not in allowed:continue
        f=line[17:21];y=int(line[11:15]);m=int(line[15:17])
        for day in range(1,32):
            entry=line[21+8*(day-1):29+8*(day-1)]
            if entry[6:7]!=" ":continue # NOAA quality flag must be blank
            try:t=datetime(y,m,day,tzinfo=TZ);v=int(entry[:5])
            except ValueError:continue
            if v==-9999 or not (now-timedelta(days=90)<=t<now):continue
            result[t.date().isoformat()][f]={"value":round(v*allowed[f],2),"measurement_flag":entry[5:6].strip(),"source_flag":entry[7:8].strip()}
    if result:write(ROOT/"data/network/daily_reports"/(meta["id"]+".json"),{"schema":1,"station":meta["id"],"source":"NOAA GHCN-Daily","reporting_day":"source-defined; not used for local-day verification","days":[{"date":d,"values":v} for d,v in sorted(result.items())]},compact=True)
    return len(result)

def station_task(meta,now):
    key=meta["id"];rows=[];status=[]
    if key in AIRPORT.values():
        try:
            raw=json.loads(get("https://aviationweather.gov/api/data/metar",{"ids":key,"format":"json","hours":96}))
            r=parse_awc_raw(raw,now,key);rows.extend(r);status.append({"source":"AWC","n":len(r)})
        except Exception as e:status.append({"source":"AWC","error":reason(e)})
        try:
            start=now.date()-timedelta(days=32);end=now.date()+timedelta(days=1)
            p={"station":key,"data":["tmpc","dwpc","relh","sknt","gust","drct","mslp"],"year1":start.year,"month1":start.month,"day1":start.day,"year2":end.year,"month2":end.month,"day2":end.day,"tz":"Etc/UTC","format":"onlycomma","latlon":"no","elev":"no","missing":"M","trace":"T","direct":"no","report_type":[3,4]}
            r=parse_iem(get(IEM,p),now,key);rows.extend(r);status.append({"source":"IEM","n":len(r)})
        except Exception as e:
            status.append({"source":"IEM","error":reason(e)})
            try:
                from reference_collect import parse_iem as temperature_only
                p["data"]="tmpc"
                r=[{"time":t.isoformat(),"values":{"temp":v},"sources":{"temp":"IEM/METAR"}} for t,v in temperature_only(get(IEM,p),key,now)]
                rows.extend(r);status.append({"source":"IEM temperature","n":len(r)})
            except Exception as e2:status.append({"source":"IEM temperature","error":reason(e2)})
    for y in sorted({now.year,(now-timedelta(days=45)).year}):
        try:
            r=parse_meteostat(gzip.decompress(download(f"https://data.meteostat.net/hourly/{y}/{meta['wmo']}.csv.gz")).decode("utf-8-sig"),now);rows.extend(r);status.append({"source":"Meteostat","n":len(r)})
        except Exception as e:status.append({"source":"Meteostat","error":reason(e)})
        try:
            id="TUI0000"+key if key in AIRPORT.values() else "TUM000"+meta["wmo"]
            r=parse_ghcnh(download(GHCNH.format(y=y,id=id)).decode("latin1"),now);rows.extend(r);status.append({"source":"NOAA GHCNh","n":len(r)})
        except Exception as e:status.append({"source":"NOAA GHCNh","error":reason(e)})
    try:status.append({"source":"NOAA GHCN-Daily","n_days":ghcnd(meta,now)})
    except Exception as e:status.append({"source":"NOAA GHCN-Daily","error":reason(e)})
    rows=merge(rows);days=summarize(rows,key,now)
    # Keep per-day measured samples with source, not forecasts; no raw station packets.
    byday=defaultdict(list)
    for r in rows:byday[ts(r["time"]).astimezone(TZ).date().isoformat()].append(r)
    for day,items in byday.items():
        path=ROOT/"data/network/hourly"/key/(day+".json")
        if path.exists():items=merge(json.loads(path.read_text())["rows"]+items)
        write(path,{"schema":1,"station":key,"date":day,"rows":items},compact=True)
    for d in days:
        p=ROOT/"data/reference/observations"/key/(d["date"]+".json");old=None
        if p.exists():
            old=json.loads(p.read_text())
            if old.get("temp_qc"):
                # Preserve previously accepted extrema; enrich other parameters.
                d={**old,"parameters":{**old.get("parameters",{}),**d["parameters"]}}
            elif old.get("hour_bins",0)>d["hour_bins"] and not d["temp_qc"]:d={**old,"parameters":d["parameters"]}
        # A new access time alone is not a change.
        if old is None or {**d,"available_at":0}!={**old,"available_at":0}:write(p,d,compact=True)
    newest=rows[-1] if rows else None
    # Existing verified daily records are not erased by a new source outage.
    old_days=[json.loads(p.read_text()) for p in (ROOT/"data/reference/observations"/key).glob("*.json")]
    accepted=sum(bool(d.get("temp_qc")) for d in old_days)
    return {**meta,"sources":status,"sample_count":len(rows),"qc_days":accepted,"latest":newest,"parameters":sorted({f for r in rows for f in r["values"]}),"status":"available" if rows else "no_observations"}
def main():
    now=datetime.now(TZ);path=ROOT/"data/network/status.json"
    try:stations=find_stations()
    except Exception as e:
        print("Station catalogue:",type(e).__name__);stations={}
    # Try known WMO identifiers even when the NOAA catalogue lacks entries.
    for code,label in KNOWN.items():
        key=AIRPORT.get(code,code)
        stations.setdefault(key,{"id":key,"wmo":code,"name":label,"latitude":None,"longitude":None,"elevation":None,"icao":AIRPORT.get(code),"scope":"Ankara public station","metadata_source":"public station identifier; coordinates not verified"})
    with ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(lambda m:station_task(m,now),stations.values()))
    write(path,{"schema":1,"checked_at":now.isoformat(),"districts":DISTRICTS,"stations":results,"source":"Meteostat CC BY 4.0; NOAA NCEI (GHCNh, GHCN-Daily); IEM METAR","scope":"known Ankara stations and regional bounding box candidates"})
    print("Stations attempted:",len(results),"observations:",sum(s["sample_count"]>0 for s in results),"quality days:",sum(s["qc_days"] for s in results))
if __name__=="__main__":main()
