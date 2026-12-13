"""Ankara Central WMO 17130: observed hourly values only, not gap-filled models."""
import csv,gzip,io
from datetime import datetime,timedelta,timezone
from urllib.request import Request,urlopen
from collections import defaultdict
from reference_collect import ROOT,TZ,number,daily,write
UTC=timezone.utc
# Only explicitly documented observation providers; unknown sources fail closed.
ALLOWED={"metar","gsa_synop","dwd_poi"}
def parse(body,now):
    reader=csv.DictReader(io.StringIO(body))
    if not {"time","temp","temp_source"}.issubset(reader.fieldnames or []):raise ValueError("unsupported schema")
    seen=defaultdict(set)
    for r in reader:
        if r["temp_source"] not in ALLOWED:continue
        try:t=datetime.fromisoformat(r["time"])
        except ValueError:continue
        if t.tzinfo is None:t=t.replace(tzinfo=UTC)
        t=t.astimezone(UTC);v=number(r["temp"])
        if v is not None and -55<=v<=55 and now-timedelta(days=45)<=t<=now:seen[t].add(v)
    return [(t,next(iter(v))) for t,v in sorted(seen.items()) if len(v)==1]
def collect(now):
    rows=[]
    for y in sorted({now.year,(now-timedelta(days=45)).year}):
        req=Request(f"https://data.meteostat.net/hourly/{y}/17130.csv.gz",headers={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"})
        with urlopen(req,timeout=30) as res:body=gzip.decompress(res.read(5_000_000)).decode("utf-8-sig")
        rows.extend(parse(body,now))
    out=daily(sorted(rows),"17130",now)
    for r in out:
        r.update(source="Meteostat and its data providers (observations only)",source_url="https://meteostat.net/docs/license",license="CC BY 4.0",kind="sampled_temperature_extrema")
        p=ROOT/"data/reference/observations/17130"/(r["date"]+".json")
        if p.exists():
            import json
            old=json.loads(p.read_text())
            if old["temp_qc"] or (old["hour_bins"]>=r["hour_bins"] and not r["temp_qc"]):continue
        write(p,r)
    return {"source":"Ankara Bölge / Meteostat","status":"available" if out else "empty","days":len(out),"qc_days":sum(r["temp_qc"] for r in out)}
