"use strict";
// Display-only emergency forecast, separate from immutable METEO archive and scores.
function normalizeBackup(raw,today){
 if(raw.timezone!=="Europe/Istanbul"||raw.utc_offset_seconds!==10800||raw.daily_units?.temperature_2m_min!=="°C"||raw.daily_units?.temperature_2m_max!=="°C"||raw.daily_units?.precipitation_sum!=="mm")throw Error("invalid units");
 const d=raw.daily;if(!d||!Array.isArray(d.time)||d.time[0]!==today)throw Error("old forecast");
 return d.time.slice(0,7).map((date,i)=>{
 const expected=new Date(Date.parse(today+"T00:00:00Z")+i*86400000).toISOString().slice(0,10);
 if(date!==expected)throw Error("date gap");
 const n=x=>typeof x==="number"&&Number.isFinite(x)?x:null,lo=n(d.temperature_2m_min?.[i]),hi=n(d.temperature_2m_max?.[i]),rain=n(d.precipitation_sum?.[i]);
 if(lo===null||hi===null||lo< -55||hi>55||lo>hi)throw Error("invalid temperature");
 return {date,tmin:lo,tmax:hi,rain:rain!==null&&rain>=0?rain:null};
 });
}
if(typeof module!=="undefined"&&module.exports)module.exports={normalizeBackup};
async function showBackup(latestDate){
 const today=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"}),root=document.getElementById("backup-forecast");
 if(!root||latestDate>=today)return;
 root.hidden=false;root.replaceChildren(el("h2","Güncel yedek tahmin"),el("p","Bugünün METEO raporu henüz yayımlanmadı. Güncel model tahmini alınıyor…","muted"));
 const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),12000);
 try{
 const url="https://api.open-meteo.com/v1/forecast?latitude=39.90&longitude=32.85&timezone=Europe%2FIstanbul&forecast_days=7&daily=temperature_2m_min,temperature_2m_max,precipitation_sum";
 const r=await fetch(url,{signal:abort.signal,cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer"});if(!r.ok)throw Error("http");
 const rows=normalizeBackup(await r.json(),today);if(rows.length!==7)throw Error("incomplete");
 root.replaceChildren(el("h2","Güncel yedek tahmin"),el("p","METEO'nun bugünkü arşivli tahmini henüz yok. Open-Meteo model tahmini · arşiv ve başarı hesabı dışında.","muted"));
 const grid=el("div",undefined,"forecast-grid");
 for(const d of rows){const card=el("div",undefined,"backup-day");card.append(el("strong",dayfmt(d.date)));const temps=el("div",undefined,"temp");temps.append(el("span",fmt(d.tmax)+"°","warm"),el("span",fmt(d.tmin)+"°","cool"));card.append(temps,el("small","Yağış: "+(d.rain===null?"—":fmt(d.rain)+" mm")));grid.append(card)}root.append(grid);
 const footer=el("p",new Date().toLocaleString("tr-TR",{timeZone:"Europe/Istanbul"})+" TSİ · ","muted");footer.append(link("Open-Meteo","https://open-meteo.com/"));root.append(footer);
 }catch{root.replaceChildren(el("h2","Bugünkü tahmin alınamadı"),el("p","Son yayımlanan rapor aşağıda. Güncel resmi tahmin için ","muted"));root.lastChild.append(link("MGM","https://www.mgm.gov.tr/"))}finally{clearTimeout(timer)}
}
