"""Daily deterministic forecast; no paid service, server, or LLM required."""
import json, statistics, math
from datetime import datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from build import valid_run
from reference_collect import ROOT,write
TZ=ZoneInfo("Europe/Istanbul")
NAMES={"ECMWF IFS","NOAA GFS","DWD ICON"}
def finite(v):return type(v) in (int,float) and math.isfinite(v)
def med(v):return round(statistics.median(v),1) if v else None
def band(v):return [min(v),max(v)] if len(v)>1 else None
def make_run(models,now,state=None):
    from adaptive import apply
    state=state or {}
    day=now.date();key=day.isoformat();accepted={}
    for m in models:
        stamp=datetime.fromisoformat(m["retrieved_at"]).astimezone(TZ)
        if m["point"]=="cankaya" and m["model"] in NAMES and stamp.date()==day and stamp<=now:
            accepted[m["model"]]=m
    days=[]
    for k in range(1,8):
        date=(day+timedelta(days=k)).isoformat();pairs=[]
        for name,m in sorted(accepted.items()):
            d=next((v for v in m["days"] if v["date"]==date and v["lead"]==k),None)
            if d and finite(d.get("tmin")) and finite(d.get("tmax")) and -55<=d["tmin"]<=d["tmax"]<=55:pairs.append((name,d))
        lows=[d["tmin"] for _,d in pairs];highs=[d["tmax"] for _,d in pairs]
        rains=[d["rain_mm"] for _,d in pairs if finite(d.get("rain_mm")) and d["rain_mm"]>=0]
        lo,hi,rain=med(lows),med(highs),med(rains);n=len(pairs)
        raw_lo,raw_hi=lo,hi
        adapted=False
        if n>=2:
            a,la=apply(state,"cankaya",k,"tmin",{name:d["tmin"] for name,d in pairs})
            b,ha=apply(state,"cankaya",k,"tmax",{name:d["tmax"] for name,d in pairs})
            if a<=b:
                lo,hi=round(a,1),round(b,1);adapted=la or ha
        spread=max(max(lows)-min(lows),max(highs)-min(highs)) if n>=2 else None
        weather="Veri yok" if not n else "Gece don ihtimali" if min(lows)<0 else "Yağış bekleniyor" if rain is not None and rain>=1 else "Yağış az" if rain is not None else "Bulutluluk bilinmiyor"
        if n and rain is not None and rain>=1 and min(lows)<0:weather="Yağış ve don ihtimali"
        agreement="Yetersiz" if n<2 else "Yakın" if spread<=2 else "Farklı" if spread<=4 else "Belirgin fark"
        ref=next(({"name":name,"tmin":d["tmin"],"tmax":d["tmax"],"rain_mm":d.get("rain_mm")} for name,d in pairs if name=="ECMWF IFS"),None)
        days.append(dict(date=date,lead=k,tmin=lo,tmax=hi,tmin_range=band(lows+[lo]) if adapted else band(lows),tmax_range=band(highs+[hi]) if adapted else band(highs),raw_model_tmin_range=band(lows),raw_model_tmax_range=band(highs),adaptive=adapted,rain_mm=rain,rain_range=band(rains),rain_label="Olasılık bilinmiyor",rain_probability=None,frost_probability=None,rain_event=rain>=1 if rain is not None else None,frost_event=lo<0 if lo is not None else None,wind_kmh=None,wind_direction=None,weather=weather,confidence="Düşük" if n<2 or k>=5 else "Orta–düşük",model_count=n,model_agreement=agreement,reference=ref,local_baseline={"name":"Çoklu model medyanı","tmin":raw_lo,"tmax":raw_hi} if n else None,models=[{"name":name,"tmin":d["tmin"],"tmax":d["tmax"],"rain_mm":d.get("rain_mm")} for name,d in pairs]))
    if not days[0]["model_count"]:return None
    frost=[d["date"][8:] for d in days if finite(d["tmin"]) and d["tmin"]<0]
    wet=[d["date"][8:] for d in days if finite(d["rain_mm"]) and d["rain_mm"]>=1]
    first=days[0]
    summary=f"İlk gün {first['tmin']:g} ile {first['tmax']:g} °C bekleniyor."
    if frost:summary+=" Haftada don riski bulunan günler var."
    if wet:summary+=" Bazı günlerde en az 1 mm yağış bekleniyor."
    if not wet and all(finite(d["rain_mm"]) for d in days):summary+=" Modeller belirgin yağış öngörmüyor."
    return dict(schema=1,id=key,issued_date=key,issued_at=now.isoformat(),target="cankaya",status="regular",method="1.2-adaptive",summary=summary,limitations="Otomatik model değerlendirmesi; yalnız doğrulanmış hedefe özgü kalibrasyon kullanılabilir. Model aralıkları güven aralığı değildir.",learning_algorithm="adaptive-ensemble-v1",learning_evaluated_at=state.get("evaluated_at"),report=f"reports/{key[:4]}/{key[5:7]}/{key}.md",sources=[{"label":"Open-Meteo · "+name+" (CC BY 4.0)","url":"https://open-meteo.com/"} for name in sorted(accepted)],aprs={"status":"unavailable","summary":"Otomatik üretimde doğrulanmış yerel APRS ölçümü yok.","effect":"Yerel düzeltme uygulanmadı.","verified_stations":0},model_access=[{"model":name,"retrieved_at":m["retrieved_at"]} for name,m in sorted(accepted.items())],days=days)
def report(r):
    def f(x):return "—" if x is None else str(x).replace(".",",")
    lines=[f"# Ankara – Çankaya | {r['issued_date']}","",r["summary"],"",f"Yayın: {r['issued_at']} (Türkiye saati).","","| Gün | En düşük °C | En yüksek °C | Yağış mm | Model sayısı |","|---|---:|---:|---:|---:|"]
    for d in r["days"]:lines.append(f"| {d['date']} | {f(d['tmin'])} | {f(d['tmax'])} | {f(d['rain_mm'])} | {d['model_count']} |")
    lines+=["","Yağış miktarı model medyanıdır. Sıcaklıkta geçmiş gerçek ölçümlerle sınanmış düzeltme varsa uygulanır; yoksa medyan kullanılır. Yağış olasılığı, rüzgar ve bulutluluk için sayısal değer üretilmedi. Güncel yerel gözlemle anlık düzeltme yapılmadı.","","[Model kayıtları](../../../data/reference/models/"+r["id"]+"/) · [Yöntem](../../../METHODOLOGY.md) · [Open-Meteo](https://open-meteo.com/) (CC BY 4.0).","","METEO deneysel, amatör bir meteoroloji projesidir. Resmi uyarılar için [MGM](https://www.mgm.gov.tr/).",""]
    return "\n".join(lines)
def main():
    now=datetime.now(TZ);key=now.date().isoformat()
    path=ROOT/"data"/"forecasts"/(key+".json")
    if path.exists():print("Original forecast retained");return
    models=[json.loads(p.read_text()) for p in (ROOT/"data"/"reference"/"models"/key).glob("*.json")]
    state_path=ROOT/"data/learning/state.json"
    state=json.loads(state_path.read_text()) if state_path.exists() else {}
    r=make_run(models,now,state)
    if r is None:print("No valid forecast; keep prior release, retry on next schedule");return
    valid_run(r)
    out=ROOT/r["report"];out.parent.mkdir(parents=True,exist_ok=True);out.write_text(report(r),encoding="utf-8")
    write(path,r)
    index=ROOT/"reports"/"README.md"
    text=index.read_text();entry=f"- [{key}]({key[:4]}/{key[5:7]}/{key}.md)"
    if entry not in text:
        # A simple chronological archive, preserve old entries and notices.
        index.write_text(text.rstrip()+"\n\n"+entry+"\n",encoding="utf-8")
    readme=ROOT/"README.md"
    import re
    readme.write_text(re.sub(r"\[Son rapor\]\([^)]+\)",f"[Son rapor]({r['report']})",readme.read_text()),encoding="utf-8")
    print("Generated",key)
if __name__=="__main__":main()
