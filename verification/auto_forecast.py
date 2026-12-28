"""Daily deterministic forecasts for Çankaya and the two measured stations.

Çankaya has no public measurement, so it gets the plain median of all models.
Ankara Bölge (17130) and Esenboğa (LTAC) get the correction in calibration.py.
No paid service, server or LLM; an issued forecast is never changed.
"""
import json,re
from datetime import datetime,timedelta,date
from calibration import MODELS,CORE,ALGORITHM,forecast,frost as frost_probability,history,median,num
from build import valid_run
from reference_collect import ROOT,TZ,write,ISSUE_HOUR
METHOD="2.2-contest"
PLACES={"cankaya":"Çankaya","17130":"Ankara Bölge","LTAC":"Esenboğa"}
RAIN_MM=1.0
DIRECTIONS=("K","KD","D","GD","G","GB","B","KB")
def rnd(v,n=1):return None if v is None else round(v,n)+0.0
def tr(v):return "—" if v is None else f"{v:g}".replace(".",",").replace("-","−")
def mean(v):
    v=[x for x in v if num(x)]
    return sum(v)/len(v) if v else None
def share(ensemble,day,field,test):
    """Mean over ensembles of the member share meeting the event, so that a
    51-member system does not outvote a 31-member one."""
    if not ensemble:return None,0
    shares=[];n=0
    for m in ensemble["models"].values():
        d=next((x for x in m if x["date"]==day),None);v=(d or {}).get(field) or []
        if len(v)>=10:shares.append(sum(test(x) for x in v)/len(v));n+=len(v)
    return (round(mean(shares),2),n) if shares else (None,0)
def precipitation_type(rain,snow_cm,tmin,tmax):
    if not rain or rain<=0:return None
    # Open-Meteo: 1 mm water equivalent = 0.7 cm fresh snow.
    part=min(1,(snow_cm or 0)/.7/rain)
    return "kar" if part>=.7 else "karla karışık yağmur" if part>=.2 else "yağmur"
def label(rain,p,kind,cloud,frost,p_frost=None):
    if rain is None and cloud is None:text="Veri yok"
    elif rain is not None and rain>=RAIN_MM:text={"kar":"Kar yağışlı","karla karışık yağmur":"Karla karışık yağmurlu"}.get(kind,"Yağmurlu")
    elif (rain or 0)>=.2 or (p or 0)>=.3:text={"kar":"Hafif kar olası","karla karışık yağmur":"Hafif karla karışık yağmur olası"}.get(kind,"Hafif yağmur olası")
    elif cloud is None:text="Yağış beklenmiyor"
    else:text="Açık" if cloud<20 else "Az bulutlu" if cloud<45 else "Parçalı bulutlu" if cloud<70 else "Çok bulutlu" if cloud<90 else "Kapalı"
    # "olası": the issued minimum is below zero but most members disagree.
    return text+("" if not frost else " · gece don" if p_frost is None or p_frost>=.5 else " · gece don olası")
def confidence(lead,spread,band):
    if band:
        half=(band[1]-band[0])/2
        return "Yüksek" if half<=1.5 else "Orta" if half<=2.2 else "Düşük"
    if spread is None:return "Düşük"
    return "Orta" if lead<=3 and spread<=3 else "Düşük"
def direction(values):
    import math
    v=[math.radians(x) for x in values if num(x)]
    if not v:return None
    a=math.atan2(sum(map(math.sin,v)),sum(map(math.cos,v)))
    return DIRECTIONS[round(math.degrees(a)%360/45)%8]
def make_day(target,issue,lead,found,ens,state,hist):
    valid=(issue+timedelta(days=lead)).isoformat();rows={}
    for name,m in found.items():
        d=next((x for x in m["days"] if x["date"]==valid and x["lead"]==lead),None)
        if d and num(d.get("tmin")) and num(d.get("tmax")) and -55<=d["tmin"]<=d["tmax"]<=55:rows[name]=d
    if not rows:return None
    get=lambda f:[d.get(f) for d in rows.values()]
    raw={f:median(get(f)) for f in ("tmin","tmax")};value=dict(raw);band={};on={};used={}
    if target!="cankaya" and lead>=1:
        for f in value:
            value[f],on[f],band[f],used[f]=forecast(state,hist,target,issue,lead,f,{n:d[f] for n,d in rows.items()})
        if value["tmin"]>value["tmax"]:value=dict(raw);on={};band={};used={}
    active=any(on.values())
    def interval(f):
        v=rnd(value[f])
        if band.get(f):return [rnd(min(v,v+band[f][0])),rnd(max(v,v+band[f][1]))]
        x=[a for a in get(f) if num(a)]
        return [min(x+[v]),max(x+[v])] if len(x)>1 else None
    lo,hi=interval("tmin"),interval("tmax")
    tmin,tmax=rnd(value["tmin"]),rnd(value["tmax"]);rain=rnd(median(get("rain_mm")));snow=rnd(median(get("snow_cm")))
    p_rain,n_rain=share(ens,valid,"rain_mm",lambda x:x>=RAIN_MM)
    # Same correction for members as for the deterministic value: distance of
    # the issued value from the median of the ensembles' parent models.
    core=median(rows[m]["tmin"] for m in CORE if m in rows)
    shift=value["tmin"]-core if active and core is not None else 0
    p_frost,n_frost=share(ens,valid,"tmin",lambda x:x+shift<0)
    p_ens=p_frost;frost_method="ensemble"
    if target!="cankaya" and lead>=1 and on.get("tmin"):p_frost,frost_method=frost_probability(state,target,lead,value["tmin"],[x+shift for x in get("tmin")],p_ens)
    spread=max(max(get("tmin"))-min(get("tmin")),max(get("tmax"))-min(get("tmax"))) if len(rows)>1 else None
    kind=precipitation_type(rain,snow,tmin,tmax);frost=tmin<0;cloud=rnd(mean(get("cloud")),0);b=[band[f] for f in band if band[f]]
    ref=rows.get("ECMWF IFS")
    return {"date":valid,"lead":lead,"tmin":tmin,"tmax":tmax,"tmin_range":lo,"tmax_range":hi,"range_kind":"error80" if b else "models","adaptive":active,
        "local_baseline":{"name":"Eski yöntem: üç model medyanı","tmin":rnd(median(rows[m]["tmin"] for m in CORE if m in rows)),"tmax":rnd(median(rows[m]["tmax"] for m in CORE if m in rows))},
        "rain_mm":rain,"rain_range":[min(x),max(x)] if len(x:=[v for v in get("rain_mm") if num(v)])>1 else None,"snow_cm":snow,"precipitation_type":kind,
        "rain_probability":p_rain,"frost_probability":p_frost,"frost_probability_ensemble":p_ens,"frost_method":frost_method,"ensemble_members":max(n_rain,n_frost),"rain_event":rain>=RAIN_MM if rain is not None else None,"frost_event":frost,
        "wind_kmh":None,"wind_max_kmh":rnd(median(get("wind_kmh")),0),"gust_kmh":rnd(median(get("gust_kmh")),0),"wind_direction":direction(get("wind_deg")),"cloud":cloud,
        "weather":label(rain,p_rain,kind,cloud,frost,p_frost),"confidence":confidence(lead,spread,max(b,key=lambda a:a[1]-a[0]) if b else None),
        "model_count":len(rows),"model_agreement":"Yetersiz" if spread is None else "Yakın" if spread<=2.5 else "Farklı" if spread<=5 else "Belirgin fark",
        "reference":{"name":"ECMWF IFS","tmin":ref["tmin"],"tmax":ref["tmax"],"rain_mm":ref.get("rain_mm")} if ref else None,
        "models":[{"name":n,"tmin":d["tmin"],"tmax":d["tmax"],"rain_mm":d.get("rain_mm")} for n,d in rows.items()],
        **({"weights":used} if active else {})}
def summarize(days):
    first=days[0];text=f"Yarın {tr(first['tmin'])} ile {tr(first['tmax'])} °C arası, {first['weather'].split(' · ')[0].lower().replace('i̇','i')}."
    wet=[d for d in days if (d["rain_mm"] or 0)>=RAIN_MM or (d["rain_probability"] or 0)>=.5];frost=[d for d in days if d["weather"].endswith("gece don")]
    text+=f" Haftada {len(wet)} gün yağış öne çıkıyor." if wet else " Haftada belirgin yağış beklenmiyor."
    if frost:text+=f" {len(frost)} gece don bekleniyor."
    return text
def make_run(models,now,state=None,target="cankaya",ens=None,hist=None):
    state=state or {};issue=now.astimezone(TZ).date();key=issue.isoformat();found={}
    for m in models:
        stamp=datetime.fromisoformat(m["retrieved_at"]).astimezone(TZ)
        if m["point"]==target and m["model"] in MODELS and stamp.date()==issue and stamp<=now:found[m["model"]]=m
    found={m:found[m] for m in MODELS if m in found}
    days=[make_day(target,issue,k,found,ens,state,hist) for k in range(1,8)]
    if any(d is None for d in days):return None
    calibrated=any(d["adaptive"] for d in days);place=PLACES[target]
    note=("Çankaya noktasında kamuya açık ölçüm yok; bu tahmin modellerin düzeltilmemiş medyanıdır ve başarısı ölçülemez." if target=="cankaya" else f"{place} istasyonunun kendi ölçümleriyle düzeltilmiştir; başka yere uygulanmaz." if calibrated else "Bu istasyonda düzeltme etkin değil; model medyanı kullanıldı.")
    return {"schema":1,"id":key,"issued_date":key,"issued_at":now.isoformat(),"target":target,"place":place,"status":"regular","method":METHOD,"summary":summarize(days),"limitations":note+(" Yağış olasılığı topluluk üyelerinin payıdır; don olasılığı istasyondaki geçmiş hatalara göre düzeltilmiştir." if any(d["frost_method"]!="ensemble" for d in days) else " Olasılıklar topluluk üyelerinin payıdır."),"learning_algorithm":ALGORITHM if calibrated else None,"learning_evaluated_at":state.get("evaluated_at") if calibrated else None,
        "report":f"reports/{key[:4]}/{key[5:7]}/{key}.md","sources":[{"label":"Open-Meteo · "+n+" (CC BY 4.0)","url":"https://open-meteo.com/"} for n in found],"model_access":[{"model":n,"retrieved_at":m["retrieved_at"]} for n,m in found.items()],"today":make_day(target,issue,0,found,ens,{},None),"days":days}
def percent(v):return "—" if v is None else "%"+str(round(v*100))
def report(runs):
    main=runs["cankaya"];stamp=datetime.fromisoformat(main["issued_at"]).strftime("%H.%M")
    lines=[f"# Ankara hava tahmini | {main['issued_date']}","",f"Yayın saati: {stamp} (Türkiye). Yöntem: {METHOD}.",""]
    for t,r in runs.items():
        lines+=[f"## {r['place']}","",r["summary"],"","| Gün | En düşük °C | En yüksek °C | Hava | Yağış mm | Yağış olasılığı | Don olasılığı | Hamle km/sa |","|---|---:|---:|---|---:|---:|---:|---:|"]
        for d in r["days"]:lines.append(f"| {d['date']} | {tr(d['tmin'])} | {tr(d['tmax'])} | {d['weather']} | {tr(d['rain_mm'])} | {percent(d['rain_probability'])} | {percent(d['frost_probability'])} | {tr(d['gust_kmh'])} |")
        lines+=["",r["limitations"],""]
    lines+=["Yağış olasılığı günde en az 1 mm, don olasılığı en düşük sıcaklığın 0 °C altına inmesi içindir.","",f"[Model kayıtları](../../../data/reference/models/{main['id']}/) · [Yöntem](../../../METHODOLOGY.md) · [Open-Meteo](https://open-meteo.com/) (CC BY 4.0).","","METEO deneysel, amatör bir projedir. Resmi uyarılar için [MGM](https://www.mgm.gov.tr/).",""]
    return "\n".join(lines)
def archive_index(root):
    """Rebuild the list of reports, newest first."""
    months=("Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık")
    lines=["# Rapor arşivi","","METEO deneysel, amatör bir meteoroloji projesidir. Resmi tahmin ve uyarılar için [MGM](https://www.mgm.gov.tr/).","","[METEO web sitesi](https://akcaoglu.github.io/meteo/) · [Ana sayfa](../README.md)"];last=None
    for p in sorted((root/"reports").glob("*/*/????-??-??.md"),reverse=True):
        d=date.fromisoformat(p.stem)
        if (d.year,d.month)!=last:last=(d.year,d.month);lines+=["",f"## {months[d.month-1]} {d.year}",""]
        extra=p.with_name(p.stem+"-update.md");lines.append(f"- [{d.day} {months[d.month-1]} {d.year}]({p.relative_to(root/'reports')})"+(f" · [akşam güncellemesi]({extra.relative_to(root/'reports')})" if extra.exists() else ""))
    return "\n".join(lines)+"\n"
def main():
    now=datetime.now(TZ);key=now.date().isoformat()
    if now.hour<ISSUE_HOUR:print("Before issue hour");return
    folder=ROOT/"data/reference";models=[json.loads(p.read_text()) for p in sorted((folder/"models"/key).glob("*.json"))]
    path=ROOT/"data/learning/state.json";state=json.loads(path.read_text()) if path.exists() else {}
    runs={};fresh=False
    for t in PLACES:
        out=ROOT/"data/forecasts"/(key+".json") if t=="cankaya" else ROOT/"data/station_forecasts"/t/(key+".json");revision=False
        if out.exists():
            # The original stays and stays scored. If the method changed later
            # the same day, the site shows a dated revision next to it.
            if t!="cankaya" or json.loads(out.read_text()).get("method")==METHOD or (ROOT/"data/revisions"/(key+".json")).exists():print("Original forecast retained",t);continue
            out=ROOT/"data/revisions"/(key+".json");revision=True
        e=folder/"ensembles"/key/(t+".json");ens=json.loads(e.read_text()) if e.exists() else None
        r=make_run(models,now,state,t,ens,history(ROOT,t) if t!="cankaya" else None)
        if r is None:print("No valid forecast yet for",t);continue
        if revision:r.update(revision=True,original_report=r["report"],report=r["report"][:-3]+"-update.md")
        valid_run(r,t);write(out,r);runs[t]=r;fresh=True;print("Generated",t,key)
    if "cankaya" in runs:
        r=runs["cankaya"];out=ROOT/r["report"];out.parent.mkdir(parents=True,exist_ok=True);out.write_text(report(runs),encoding="utf-8")
        readme=ROOT/"README.md";readme.write_text(re.sub(r"\[Son rapor\]\([^)]+\)",f"[Son rapor]({r['report']})",readme.read_text()),encoding="utf-8")
    if fresh:(ROOT/"reports/README.md").write_text(archive_index(ROOT),encoding="utf-8")
if __name__=="__main__":main()
