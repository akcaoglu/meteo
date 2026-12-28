import re,sys,io,time,json
from collections import defaultdict
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"METEO amateur research (github.com/akcaoglu/meteo)"}
def get(u,t=60):
    with urlopen(Request(u,headers=UA),timeout=t) as r:return r.read()
def bufr():
    import eccodes as e,tempfile
    b="https://opendata.dwd.de/weather/weather_reports/synoptic/international/";l=get(b).decode()
    f=sorted(x for x in set(re.findall(r'href="([^"]*bufr[^"]*\.bin)"',l)) if "latest" not in x);print("files",len(f))
    hit=defaultdict(dict);err=0
    def body(x):
        try:return x,get(b+x)
        except Exception as ex:return x,b""
    for x,d in ThreadPoolExecutor(4).map(body,f):
        with tempfile.NamedTemporaryFile() as t:
            t.write(d);t.flush()
            with open(t.name,"rb") as fh:
                while True:
                    try:m=e.codes_bufr_new_from_file(fh)
                    except Exception:err+=1;break
                    if m is None:break
                    try:
                        e.codes_set(m,"unpack",1);n=e.codes_get(m,"numberOfSubsets")
                        for i in range(1,n+1):
                            p=f"/subsetNumber={i}/" if n>1 else ""
                            try:bl=e.codes_get_array(m,"blockNumber");st=e.codes_get_array(m,"stationNumber")
                            except Exception:break
                            k=i-1 if len(bl)>1 else 0;ks=i-1 if len(st)>1 else 0
                            if bl[k]!=17:continue
                            s=f"17{st[ks]:03d}"
                            def g(key):
                                try:
                                    a=e.codes_get_array(m,key);return a[i-1] if n>1 and len(a)==n else list(a)[:4]
                                except Exception:return None
                            hit[s][(str(g("hour")),x[9:23])]={q:str(g(q)) for q in ("day","hour","airTemperature","totalPrecipitationPast6Hours","totalPrecipitationOrTotalWaterEquivalent")}
                    except Exception:err+=1
                    finally:e.codes_release(m)
    print("err",err,"stations",len(hit),{k:len(v) for k,v in sorted(hit.items())})
    for s in ("17130","17128","17129"):
        print(s);[print("  ",k,v) for k,v in sorted(hit.get(s,{}).items(),key=lambda z:z[0][1])]
def tg():
    for u in ("https://tgftp.nws.noaa.gov/SL.us008001/DF.an/DC.sflnd/","https://tgftp.nws.noaa.gov/data/raw/sm/","https://tgftp.nws.noaa.gov/data/raw/si/","https://tgftp.nws.noaa.gov/data/raw/sn/"):
        try:
            l=get(u).decode("latin1");f=re.findall(r'href="([^"?/][^"]*)"',l);tu=[x for x in f if "tu" in x.lower()[:14]];print(u,len(f),f[:5],"TU:",tu[:20])
            for x in tu[:8]:print("   ",x,get(u+x).decode("latin1")[:700])
        except Exception as ex:print(u,ex)
def tg2():
    b="https://tgftp.nws.noaa.gov/SL.us008001/DF.an/DC.sflnd/"
    for d in re.findall(r'href="(DS[^"]*/)"',get(b).decode("latin1")):
        l=get(b+d).decode("latin1");f=re.findall(r'href="(sn\.\d{4}\.txt)"',l);t=re.findall(r'(sn\.last|ls-lt)',l);print(d,len(f),t[:2]);h=set();n=0
        if "syn" in d:
            def body(x):
                try:return get(b+d+x).decode("latin1")
                except Exception:return ""
            for s in ThreadPoolExecutor(4).map(body,f):
                n+=len(s)
                for a in re.finditer(r"AAXX\s+(\d{5})(.*?)(?=AAXX|\Z)",s,re.S):
                    for m in re.finditer(r"\b(17130|17128)\s+([^=]*)=",a[2]):h.add((a[1],m[1]," ".join(m[2].split())[:120]))
            print("bytes",n);[print("  ",x) for x in sorted(h)]
def noaawis():
    print(get("https://wis2node.globaldata.nws.noaa.gov/collections/synop_features/items?f=json&station_identifier=0-20000-0-17130&limit=5").decode()[:1500])
for f in (bufr,tg,tg2,noaawis):
    print("\n=====",f.__name__);a=time.time()
    try:f()
    except Exception as ex:print("FAIL",type(ex).__name__,ex)
    print("sec",round(time.time()-a))
