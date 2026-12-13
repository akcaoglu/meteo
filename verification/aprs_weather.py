"""Offline decoder of uncompressed APRS position weather packets.
Input is a PRIVATE text export, one 'epoch: TNC2 packet' per line.
No network access, no station identities in the output, no raw data in Git.
"""
import argparse, calendar, json, re, math
from datetime import datetime, timezone, timedelta
from pathlib import Path
UTC=timezone.utc
WX=re.compile(r"_(\d{3}|\.\.\.)/(\d{3}|\.\.\.)(g(?:\d{3}|\.\.\.))?(t(?:-?\d{2,3}|\.\.\.))")
FIELD=re.compile(r"([rpP])(\d{3}|\.\.\.)|h(\d{2}|\.\.)|b(\d{5}|\.\.\.\.\.)")
def n(v):
    return int(v) if v and "." not in v else None
def scale(v, factor):
    return round(v*factor,3) if v is not None else None
def timestamp(payload, received):
    m=re.match(r"[@/](\d{2})(\d{2})(\d{2})z",payload)
    if not m: return None
    day,hour,minute=map(int,m.groups())
    candidates=[]
    for delta in (-1,0,1):
        month=(received.year*12+received.month-1+delta)
        y,mo=divmod(month,12);mo+=1
        if 1<=day<=calendar.monthrange(y,mo)[1] and hour<24 and minute<60:
            candidates.append(datetime(y,mo,day,hour,minute,tzinfo=UTC))
    return min(candidates,key=lambda d:abs((received-d).total_seconds())) if candidates else None
def decode(line,asof):
    m=re.match(r"\s*(\d{10}):\s*[^>\s]+>[^:]+:(.*)",line)
    if not m:return None
    recv=datetime.fromtimestamp(int(m[1]),UTC)
    if recv>asof:return None
    payload=m[2];w=WX.search(payload)
    if not w:return None
    t=n(w[4][1:]);d=n(w[1]);speed=n(w[2]);gust=n(w[3][1:]) if w[3] else None
    stamp=timestamp(payload,recv)
    lag=(recv-stamp).total_seconds()/60 if stamp else None
    time_ok=lag is not None and -2<=lag<=15
    out={"received_at":recv.isoformat(),"measured_at":stamp.isoformat() if stamp else None,
         "time_ok":time_ok,"clock_offset_min":round(lag,2) if lag is not None else None,
         "temp_c":round((t-32)*5/9,3) if t is not None else None,
         "wind_direction":d if d is not None and 0<=d<=360 else None,
         "wind_kmh":scale(speed,1.609344),"gust_kmh":scale(gust,1.609344),
         "rain_1h_mm":None,"rain_24h_mm":None,"rain_midnight_mm":None,
         "humidity":None,"pressure_hpa":None}
    # Parse only contiguous weather fields; never parse software/comment text.
    pos=w.end()
    while (f:=FIELD.match(payload,pos)):
        if f[1]:
            key={"r":"rain_1h_mm","p":"rain_24h_mm","P":"rain_midnight_mm"}[f[1]]
            out[key]=scale(n(f[2]),.254)
        elif f[3]:
            h=n(f[3]);out["humidity"]=100 if h==0 else h
        elif f[4]:
            p=n(f[4]);out["pressure_hpa"]=p/10 if p is not None and 6500<=p<=11000 else None
        pos=f.end()
    if out["temp_c"] is not None and not -70<=out["temp_c"]<=65:out["temp_c"]=None
    if out["temp_c"] is not None and out["humidity"]:
        t=out["temp_c"];a=math.log(out["humidity"]/100)+17.62*t/(243.12+t)
        out["dewpoint_c"]=round(243.12*a/(17.62-a),2)
    else:out["dewpoint_c"]=None
    return out
def read_series(lines,asof):
    # Exact repeated timestamp+measurements removed; do not equate separate
    # legitimate measurements merely because their values are the same.
    rows={}
    for line in lines:
        r=decode(line,asof)
        if r:
            key=(r["measured_at"] or r["received_at"],tuple(r[k] for k in ("temp_c","humidity","pressure_hpa","wind_kmh","gust_kmh","wind_direction","rain_1h_mm","rain_24h_mm","rain_midnight_mm")))
            if key not in rows or r["received_at"]<rows[key]["received_at"]:rows[key]=r
    return sorted(rows.values(),key=lambda r:r["received_at"])
def pressure_trend(rows, hours, asof, verified_only=True):
    # Receive-time fallback is contextual only, not a measured-time trend.
    key="measured_at" if verified_only else "received_at"
    a=[r for r in rows if r["pressure_hpa"] is not None and (r["time_ok"] or not verified_only)]
    a.sort(key=lambda r:r[key])
    if len(a)<2:return None
    end=a[-1];et=datetime.fromisoformat(end[key])
    if not 0<=(asof-et).total_seconds()<=10800:return None
    target=et-timedelta(hours=hours)
    start=min(a[:-1],key=lambda r:abs((datetime.fromisoformat(r[key])-target).total_seconds()))
    gap=abs((datetime.fromisoformat(start[key])-target).total_seconds())
    if gap>900:return None
    return {"hpa":round(end["pressure_hpa"]-start["pressure_hpa"],2),"hours":round((et-datetime.fromisoformat(start[key])).total_seconds()/3600,2),"basis":key}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("private_file");p.add_argument("--asof",required=True)
    a=p.parse_args();now=datetime.fromisoformat(a.asof)
    if now.tzinfo is None:p.error("asof must have UTC offset")
    rows=read_series(Path(a.private_file).read_text().splitlines(),now)
    print(json.dumps({"count":len(rows),"time_ok":sum(r["time_ok"] for r in rows),"latest":rows[-1] if rows else None,"trends":{str(h):pressure_trend(rows,h,now) for h in (1,3,6,12,24)},"receive_time_context":{str(h):pressure_trend(rows,h,now,False) for h in (1,3,6,12,24)}},indent=2,allow_nan=False))
if __name__=="__main__":main()
