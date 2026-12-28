import re,json,gzip,csv,io,time
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from datetime import datetime,timedelta,timezone
from collections import defaultdict
UA={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}
def get(u,p=None,t=120,n=None):
    if p:u+="?"+urlencode(p,doseq=True)
    with urlopen(Request(u,headers=UA),timeout=t) as r:return r.read(n) if n else r.read()
def run(name,f):
    print("\n=====",name);a=time.time()
    try:f()
    except Exception as e:
        b=""
        try:b=e.read()[:300].decode()
        except Exception:pass
        print("FAIL",type(e).__name__,str(e)[:200],b)
    print("sec",round(time.time()-a,1))
now=datetime.now(timezone.utc)
STN=("17130","17128","17129","17127","17131")
def dwd():
    b="https://opendata.dwd.de/weather/weather_reports/synoptic/international/";l=get(b).decode()
    f=sorted(set(re.findall(r'href="(gda01-synop-\d{12}\.txt)"',l)));print("txt files",len(f),f[0],f[-1],"now",now)
    hits=defaultdict(dict);group="";txt=""
    for x in f:
        s=get(b+x).decode("latin1");txt=s
        for h in re.finditer(r"AAXX\s+(\d{2})(\d{2})\d(.*?)(?=AAXX|\Z)",s,re.S):
            for m in re.finditer(r"\b(17\d{3})\s+([^=]*)=",h[3]):
                hits[m[1]].setdefault(h[1]+h[2],(x[12:24]," ".join(m[2].split())))
    print("sample",repr(txt[:300]));print("Turkish stations",len(hits),{k:len(v) for k,v in sorted(hits.items())})
    for s in STN:
        for t,(x,m) in sorted(hits.get(s,{}).items()):print(s,"obs",t,"file",x,m[:150])
def dwd_bufr():
    b="https://opendata.dwd.de/weather/weather_reports/synoptic/international/";l=get(b).decode()
    f=re.findall(r'href="([^"]*bufr[^"]*\.bin)"',l);print(len(f),f[:1],f[-1:])
def poi():
    l=get("https://opendata.dwd.de/weather/weather_reports/poi/").decode();f=re.findall(r'href="(17[^"]*)"',l);print(f[:60])
    for x in f:
        if x.startswith("17130"):print(get("https://opendata.dwd.de/weather/weather_reports/poi/"+x).decode("latin1")[:1500])
def mosmix():
    c=get("https://www.dwd.de/DE/leistungen/met_verfahren_mosmix/mosmix_stationskatalog.cfg?view=nasPublication&nn=16102").decode("latin1")
    print([x for x in c.splitlines() if re.search(r"ANKARA|ESENB|ETIMES|\b171[23]\d\b",x,re.I)])
def mosmix2():
    import zipfile
    for s in STN:
        try:
            z=zipfile.ZipFile(io.BytesIO(get(f"https://opendata.dwd.de/weather/local_forecasts/mos/MOSMIX_L/single_stations/{s}/kml/MOSMIX_L_LATEST_{s}.kmz")));k=z.read(z.namelist()[0]).decode("latin1")
            print(s,re.findall(r"<dwd:IssueTime>(.*?)<",k),re.findall(r"<kml:(?:name|description|coordinates)>(.*?)<",k),len(re.findall("TimeStep>",k)))
            for e in ("TTT","TN","TX","R101","Rd10","RRdc","FXh"):
                m=re.search(rf'elementName="{e}">\s*<dwd:value>(.*?)<',k,re.S);print("  ",e,m[1].split()[:60] if m else None)
        except Exception as e:print(s,"FAIL",e)
def ogimet():
    p={"begin":(now-timedelta(days=2)).strftime("%Y%m%d%H00"),"end":now.strftime("%Y%m%d%H00"),"block":"17130"}
    print(get("https://www.ogimet.com/cgi-bin/getsynop",p).decode("latin1")[-4500:])
def mf():
    d=json.loads(get("https://www.data.gouv.fr/api/1/datasets/686f8595b351c06a3a790867/"))
    print(d["license"],d.get("frequency"),d["description"][:800])
    r=[(x["title"],x["url"],x["last_modified"],x.get("filesize")) for x in d["resources"]];print(*r[:4],*r[-4:],sep="\n")
    u=next(x["url"] for x in d["resources"] if "2026" in x["title"])
    z=gzip.open(io.BytesIO(get(u,t=600)),"rt",encoding="utf-8",errors="replace");head=z.readline();print(head[:900])
    sep=";" if head.count(";")>5 else ",";n=defaultdict(int);last={};keep=[];tot=0
    H=[c.strip('"') for c in head.strip().split(sep)]
    for line in z:
        tot+=1
        m=re.search(r'(?<!\d)(17\d{3})(?!\d)',line[:60])
        if m and re.search(r'(^|[;,"-])0?17\d{3}[;,"]',line[:60]):
            n[m[1]]+=1;last[m[1]]=line[:200]
            if m[1]=="17130":keep.append(line)
    print("rows",tot,"turkish",len(n),{k:n[k] for k in sorted(n)});
    for l in keep[:2]+keep[-6:]:print({k:v for k,v in zip(H,l.strip().split(sep)) if v not in ("","mq")})
    # rain reports
def wis2():
    d=json.loads(get("https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items",{"q":"Türkiye","f":"json","limit":50}))
    print(d.get("numberMatched"))
    for x in d["features"]:print(x["id"],x["properties"].get("title"),x["properties"].get("wmo:dataPolicy"))
    for q in ("tr-mgm","mgm","turkish"):
        d=json.loads(get("https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items",{"q":q,"f":"json","limit":50}));print(q,[(x["id"],x["properties"].get("wmo:dataPolicy")) for x in d["features"]])
def metno():
    d=json.loads(get("https://api.met.no/weatherapi/locationforecast/2.0/compact",{"lat":39.9,"lon":32.85}));t=d["properties"]["timeseries"];print(len(t),t[0]["time"],t[-1]["time"],d["properties"]["meta"]["updated_at"],t[0]["data"])
def noaa():
    y=now.year
    s=get(f"https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/{y}/psv/GHCNh_TUM00017130_{y}.psv").decode("latin1").splitlines();h=s[0].split("|");r=dict(zip(h,s[-1].split("|")));print("GHCNh last",r["DATE"],{k:v for k,v in r.items() if v and ("precip" in k or k=="temperature" or "remarks" in k)})
def ens():
    for m in ("ecmwf_ifs025","ecmwf_aifs025","ecmwf_aifs025_ensemble","gfs025","ncep_aigefs025","icon_eu","icon_eu_eps","dwd_icon_eu_eps","dwd_icon_eps_eu","icon_global","gem_global","ukmo_global_ensemble_20km","google_weathernext2_ensemble","google_weathernext2","weathernext2","bom_access_global_ensemble"):
        try:
            d=json.loads(get("https://ensemble-api.open-meteo.com/v1/ensemble",{"latitude":39.9,"longitude":32.85,"forecast_days":8,"timezone":"Europe/Istanbul","daily":"temperature_2m_min,precipitation_sum","models":m}))["daily"]
            k=[x for x in d if x.startswith("temperature")];print(m,"members",len(k),"days",sum(v is not None for v in d[k[0]]),[d[x][1] for x in k[:4]])
        except Exception as e:
            b=""
            try:b=e.read()[:130].decode()
            except Exception:pass
            print(m,"FAIL",e,b)
        time.sleep(1)
for n,f in list(globals().items()):
    if callable(f) and getattr(f,"__module__",None)=="__main__" and n not in("get","run"):run(n,f)
