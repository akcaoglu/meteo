"""Turn silent data outages into one GitHub issue that opens and closes itself."""
import json,os,subprocess
from datetime import date,datetime,timedelta
from reference_collect import ROOT,TZ,MODELS,ISSUE_HOUR
TITLE="METEO: veri kesintisi"
MAX_AGE={"17130":12,"LTAC":4}   # days since the last accepted measured day
MAX_SYNOP=timedelta(hours=36)
def problems(root,now):
    today=now.date();out=[]
    for s,limit in MAX_AGE.items():
        last=max((o["date"] for o in (json.loads(p.read_text()) for p in (root/"data/reference/observations"/s).glob("*.json")) if o.get("temp_qc")),default=None)
        if last is None or (today-date.fromisoformat(last)).days>limit:out.append(f"{s}: son kalite kontrollü ölçüm günü {last or 'yok'} (sınır {limit} gün)")
    p=root/"data/reference/synop/status.json"
    for s,t in (json.loads(p.read_text())["latest"] if p.exists() else {}).items():
        if t is None or now-datetime.fromisoformat(t)>MAX_SYNOP:out.append(f"{s}: son istasyon raporu {t or 'yok'}")
    if now.hour>=ISSUE_HOUR+3:
        key=today.isoformat();n=len(list((root/"data/reference/models"/key).glob("*-cankaya.json")))
        if n<4:out.append(f"Bugün yalnız {n}/{len(MODELS)} model alındı")
        if not (root/"data/forecasts"/(key+".json")).exists():out.append("Bugünün tahmini üretilmedi")
        if not (root/"data/reference/ensembles"/key/"cankaya.json").exists():out.append("Olasılık verisi alınamadı")
    return out
def gh(*a):return subprocess.run(["gh",*a],capture_output=True,text=True,check=True).stdout.strip()
def main():
    now=datetime.now(TZ);found=problems(ROOT,now)
    print("Health:",found or "ok")
    if not os.getenv("GH_TOKEN"):return
    repo=os.environ.get("GITHUB_REPOSITORY","akcaoglu/meteo");base=f"repos/{repo}/issues"
    number=next((str(i["number"]) for i in json.loads(gh("api",base+"?state=open&per_page=100")) if i["title"]==TITLE),"")
    body="Otomatik denetim aşağıdaki sorunları buldu. Veri düzelince bu kayıt kendiliğinden kapanır.\n\n"+"\n".join("- "+x for x in found)+f"\n\nSon denetim: {now:%Y-%m-%d %H:%M} TSİ"
    if found and number:gh("api","-X","PATCH",f"{base}/{number}","-f","body="+body)
    elif found:gh("api",base,"-f","title="+TITLE,"-f","body="+body)
    elif number:gh("api","-X","PATCH",f"{base}/{number}","-f","state=closed","-f","body="+body.split("\n\n")[0]+"\n\nVeri akışı normale döndü.")
if __name__=="__main__":main()
