"""Publish current METAR observations only. No forecast/model input."""
import json, math, csv, io
from datetime import datetime, timedelta, timezone
from reference_collect import ROOT, get, number, IEM, write
UTC=timezone.utc
STATIONS=("LTAD","LTAC")
def bounded(value,lo,hi):
    v=number(value)
    return v if v is not None and lo<=v<=hi else None
def humidity(t,d):
    if d is None or d>t+1:return None
    return round(min(100,100*math.exp(17.62*d/(243.12+d)-17.62*t/(243.12+t))))
def observed_condition(wx,covers):
    wx=(wx or "").upper()
    if "TS" in wx:return "Gök gürültülü sağanak"
    if "SN" in wx and "RA" in wx:return "Karla karışık yağmur"
    if "SN" in wx or "SG" in wx:return "Kar yağışı"
    if "FZRA" in wx or "FZDZ" in wx:return "Donan yağış"
    if "RA" in wx:return "Yağmurlu"
    if "DZ" in wx:return "Çisenti"
    if "FG" in wx:return "Sisli"
    if "BR" in wx:return "Puslu"
    if wx and wx not in ("NSW","//"):return "Hava olayı bildirildi"
    for cover,label in (("OVC","Kapalı"),("BKN","Çok bulutlu"),("SCT","Parçalı bulutlu"),("FEW","Az bulutlu"),("VV","Gökyüzü görülemiyor"),("CLR","Açık"),("SKC","Açık"),("CAVOK","Görüş iyi; belirgin bulut yok"),("NSC","Belirgin bulut yok"),("NCD","Bulut tespit edilmedi")):
        if cover in covers:return label
    return None
def observation(station,stamp,t,dew,wind,wx,covers,source,now):
    if station not in STATIONS or not 0<=(now-stamp).total_seconds()<=90*60:return None
    t=bounded(t,-55,55)
    if t is None:return None
    d=bounded(dew,-90,55)
    w=bounded(wind,0,200)
    return {"kind":"station_observation","station":station,"observed_at":stamp.isoformat(),"temperature_c":t,"humidity_percent":humidity(t,d),"wind_kmh":round(w*1.852,1) if w is not None else None,"condition":observed_condition(wx,covers),"source":source}
def parse_awc(raw,now):
    if not isinstance(raw,list):raise ValueError("invalid METAR response")
    result=[]
    for r in raw:
        stamp=number(r.get("obsTime"))
        if stamp is None:continue
        try:t=datetime.fromtimestamp(stamp,UTC)
        except (ValueError,OverflowError,OSError):continue
        covers={c.get("cover") for c in (r.get("clouds") or []) if isinstance(c,dict)}
        if r.get("cover"):covers.add(r["cover"])
        if " CAVOK " in " "+str(r.get("rawOb") or "")+" ":covers.add("CAVOK")
        x=observation(r.get("icaoId"),t,r.get("temp"),r.get("dewp"),r.get("wspd"),r.get("wxString"),covers,"awc",now)
        if x:result.append(x)
    return result
def iem(station,now):
    start=now.date()-timedelta(days=1);end=now.date()+timedelta(days=1)
    params={"station":station,"data":["tmpc","dwpc","sknt","wxcodes","skyc1","skyc2","skyc3","skyc4"],"year1":start.year,"month1":start.month,"day1":start.day,"year2":end.year,"month2":end.month,"day2":end.day,"tz":"Etc/UTC","format":"onlycomma","latlon":"no","elev":"no","missing":"M","trace":"T","direct":"no","report_type":[3,4]}
    body=get(IEM,params)
    rows=csv.DictReader(io.StringIO("\n".join(x for x in body.splitlines() if not x.startswith("#"))))
    result=[]
    for r in rows:
        if r.get("station")!=station:continue
        try:t=datetime.strptime(r["valid"],"%Y-%m-%d %H:%M").replace(tzinfo=UTC)
        except (ValueError,KeyError):continue
        wx=r.get("wxcodes")
        if wx in ("M",""):wx=None
        x=observation(station,t,r.get("tmpc"),r.get("dwpc"),r.get("sknt"),wx,{r.get("skyc"+str(i)) for i in range(1,5)},"iem",now)
        if x:result.append(x)
    return result
def select(rows):
    # Reject same-station, same-time conflicting temperatures; select freshest per station.
    groups={}
    for r in rows:groups.setdefault((r["station"],r["observed_at"]),[]).append(r)
    good=[]
    for g in groups.values():
        if len({x["temperature_c"] for x in g})==1:good.append(next((x for x in g if x["source"]=="awc"),g[0]))
    return [max([x for x in good if x["station"]==s],key=lambda x:x["observed_at"]) for s in STATIONS if any(x["station"]==s for x in good)]
def main():
    now=datetime.now(UTC);rows=[]
    try:rows=parse_awc(json.loads(get("https://aviationweather.gov/api/data/metar",{"ids":",".join(STATIONS),"format":"json","hours":2})),now)
    except Exception as e:print("AWC:",type(e).__name__)
    for s in STATIONS:
        if not any(r["station"]==s for r in rows):
            try:rows.extend(iem(s,now))
            except Exception as e:print(s,"IEM:",type(e).__name__)
    selected=select(rows)
    path=ROOT/"data/live/latest.json"
    # Preserve earlier data when all sources fail. Browser independently expires it.
    if not selected:print("No fresh observation");return
    write(path,{"schema":1,"observations":selected})
    print("Fresh station observations:",[(x["station"],x["observed_at"]) for x in selected])
if __name__=="__main__":main()
