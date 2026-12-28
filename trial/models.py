"""Would extra models lower the error? Same sequential test as production."""
import sys,json,time,csv,statistics as st
from pathlib import Path
from datetime import datetime,timedelta,date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"verification"))
import backfill as B,contest as C
from calibration import *
B.START=date(2024,8,1)
B.fetch.__defaults__=(None,45,3)
ROOT=Path(__file__).resolve().parents[1]
CAND={"IFS HRES 9km":"ecmwf_ifs","ARPEGE Europe":"meteofrance_arpege_europe","ARPEGE World":"meteofrance_arpege_world","JMA GSM":"jma_gsm","KMA GDPS":"kma_gdps","CMA GRAPES":"cma_grapes_global","ICON-EU":"icon_eu","GraphCast":"gfs_graphcast025","AIGFS":"ncep_aigfs025","HGEFS":"ncep_hgefs025_ensemble_mean"}
today=datetime.now(TZ).date();end=today-timedelta(days=1);got={}
for point in ("17130","LTAC"):
    for n,c in [(sys.argv[1],CAND[sys.argv[1]])]:
        for i in range(3):
            try:got[point,n]=B.model_days(c,point,end,{});break
            except Exception as e:
                b=""
                try:b=e.read()[:160].decode()
                except Exception:pass
                print(point,n,type(e).__name__,e,b,flush=True)
                if getattr(e,"code",0)==400:break
                time.sleep(20)
        v=got.get((point,n),{});ks={k:sum(k in x for x in v.values()) for k in range(1,8)};print(point,n,ks,min(v,default=None),flush=True);time.sleep(8)
Path("trial/out").mkdir(exist_ok=True)
json.dump({f"{p}|{n}":v for (p,n),v in got.items()},open("trial/out/models.json","w"))
