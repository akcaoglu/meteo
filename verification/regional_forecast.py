import json
from datetime import datetime
from adaptive import TZ,apply,num,base
from reference_collect import ROOT,write
def main():
    now=datetime.now(TZ);day=now.date().isoformat()
    p=ROOT/"data/learning/state.json"
    if not p.exists():return
    state=json.loads(p.read_text());models=[json.loads(x.read_text()) for x in (ROOT/"data/reference/models"/day).glob("*.json")]
    for target in sorted({m["point"] for m in models if m["point"]!="cankaya"}):
        out=ROOT/"data/learning/reference_forecasts"/target/(day+".json")
        if out.exists():continue
        selected=[m for m in models if m["point"]==target and datetime.fromisoformat(m["retrieved_at"])<=now]
        days=[]
        for k in range(1,8):
            row={"lead":k}
            for f in ("tmin","tmax"):
                values={m["model"]:d[f] for m in selected for d in m["days"] if d["lead"]==k and num(d.get(f))}
                if values:
                    row["date"]=next(d["date"] for m in selected for d in m["days"] if d["lead"]==k)
                    v,on=apply(state,target,k,f,values);row[f]=round(v,1);row[f+"_baseline"]=round(base(values),1);row[f+"_adaptive"]=on
            if row.get("tmin",0)>row.get("tmax",999):row["tmin"]=row["tmin_baseline"];row["tmax"]=row["tmax_baseline"];row["tmin_adaptive"]=row["tmax_adaptive"]=False
            if "date" in row:days.append(row)
        if days:write(out,{"schema":1,"target":target,"issued_at":now.isoformat(),"algorithm":state["algorithm"],"days":days})
if __name__=="__main__":main()
