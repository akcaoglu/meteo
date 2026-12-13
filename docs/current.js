"use strict";
(function(){
const valid=x=>typeof x==="number"&&Number.isFinite(x);
const stationNames={local:"Çankaya · yerel istasyon",LTAD:"Etimesgut · havalimanı",LTAC:"Esenboğa · havalimanı"};
const sources={local:"Yerel gözlem ağı",awc:"NOAA / METAR",iem:"IEM / METAR"};
function normalize(raw,now=Date.now()){
 if(raw?.schema!==1||!Array.isArray(raw.observations))throw Error("not observations");
 const fresh=raw.observations.filter(r=>{
   const stamp=Date.parse(r.observed_at),age=now-stamp;
   return r.kind==="station_observation"&&Object.hasOwn(stationNames,r.station)&&Object.hasOwn(sources,r.source)&&(r.station==="local"?r.source==="local"&&r.time_verified===true:r.source!=="local")&&valid(stamp)&&age>=0&&age<=90*60000&&valid(r.temperature_c)&&r.temperature_c>=-55&&r.temperature_c<=55;
 });
 const chosen=["local","LTAD","LTAC"].map(s=>fresh.filter(r=>r.station===s).sort((a,b)=>Date.parse(b.observed_at)-Date.parse(a.observed_at))[0]).find(Boolean);
 if(!chosen)throw Error("no fresh observation");return chosen;
}
if(typeof module!=="undefined"&&module.exports){module.exports={normalize};return}
const body=document.getElementById("current-body"),button=document.getElementById("current-refresh");
if(!body||!button)return;
const make=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const format=(v,unit)=>valid(v)?v.toLocaleString("tr-TR",{maximumFractionDigits:1})+unit:"—";
const base="https://raw.githubusercontent.com/akcaoglu/meteo/main/data/live/";
let last=null,busy=false;
function render(v){
 const age=Math.floor((Date.now()-Date.parse(v.observed_at))/60000);
 const main=make("div",undefined,"current-main");
 main.append(make("span",stationNames[v.station],"current-condition"),make("strong",format(v.temperature_c,"°C")),make("span",v.condition||"Hava durumu bildirilmedi","current-condition"),make("span","Ölçüm: "+new Date(v.observed_at).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+" TSİ · "+age+" dk önce","current-time"));
 const facts=make("div",undefined,"current-facts");
 for(const [name,value] of [[v.source==="local"?"Nem":"Nem (hesaplanan)",format(v.humidity_percent,"%")],["Rüzgar",format(v.wind_kmh," km/sa")],["Kaynak",sources[v.source]]]){const fact=make("div",undefined,"current-fact");fact.append(make("small",name),make("strong",value));facts.append(fact)}
 const heading=make("div",undefined,"current-weather-head");heading.append(main);if(v.condition&&typeof weatherIcon==="function")heading.append(weatherIcon(v.condition,true));body.replaceChildren(heading,facts);
 if(v.station!=="local")body.append(make("p","Çankaya için güncel yerel ölçüm yok. Gösterilen değer havalimanına aittir.","current-time"));
}
function unavailable(){body.replaceChildren(make("p","Güncel gerçek ölçüm alınamıyor.","current-condition"),make("p","Son 90 dakika içinde doğrulanmış ölçüm yok. Günlük tahmin aşağıda.","current-time"))}
async function refresh(){
 if(busy)return;busy=true;button.disabled=true;
 const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),12000);
 const read=async name=>{try{const r=await fetch(base+name+"?t="+Math.floor(Date.now()/60000),{signal:abort.signal,cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer"});if(!r.ok)return [];const j=await r.json();return j.schema===1&&Array.isArray(j.observations)?j.observations:[]}catch{return []}};
 try{const [local,official]=await Promise.all([read("local.json"),read("latest.json")]);last=normalize({schema:1,observations:[...local,...official]});render(last)}
 catch{if(last&&Date.now()-Date.parse(last.observed_at)<=90*60000){render(last);body.append(make("p","Yenileme başarısız; son ölçüm gösteriliyor.","current-time"))}else{last=null;unavailable()}}
 finally{clearTimeout(timeout);button.disabled=false;busy=false}
}
button.addEventListener("click",refresh);refresh();
setInterval(()=>{if(last&&Date.now()-Date.parse(last.observed_at)>90*60000){last=null;unavailable()}else if(last&&!busy)render(last)},60000);
setInterval(()=>{if(!document.hidden)refresh()},5*60000);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh()});
})();
