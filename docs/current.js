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
function parseIemCsv(text,now=Date.now()){
 const lines=text.split(/\r?\n/).filter(l=>l.trim()&&!l.startsWith("#"));
 if(!lines.length)return [];
 // IEM CSV is quoted where needed; do not split quoted weather fields on commas.
 const split=line=>{const out=[];let v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++}else q=!q}else if(c===","&&!q){out.push(v);v=""}else v+=c}out.push(v);return out};
 const head=split(lines.shift()),rows=[];
 if(!["station","valid","tmpc"].every(k=>head.includes(k)))return [];
 const n=v=>v!==undefined&&v.trim()!==""&&v!=="M"&&Number.isFinite(Number(v))?Number(v):null;
 for(const line of lines){
   const fields=split(line),r=Object.fromEntries(head.map((k,i)=>[k,fields[i]]));
   if(!["LTAC","LTAD"].includes(r.station)||!/^\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})?$/.test(r.valid||""))continue;
   const stamp=Date.parse(r.valid.replace(" ","T")+"Z"),age=now-stamp,t=n(r.tmpc),d=n(r.dwpc),w=n(r.sknt);
   if(!Number.isFinite(stamp)||age<0||age>90*60000||t===null||t< -55||t>55)continue;
   const humidity=d!==null&&d>=-90&&d<=t+1?Math.round(Math.min(100,100*Math.exp(17.62*d/(243.12+d)-17.62*t/(243.12+t)))):null;
   const covers=[r.skyc1,r.skyc2,r.skyc3,r.skyc4],wx=r.wxcodes||"";
   let condition=null;
   if(/TS/.test(wx))condition="Gök gürültülü sağanak";else if(/SN/.test(wx)&&/RA/.test(wx))condition="Karla karışık yağmur";else if(/SN/.test(wx))condition="Kar yağışı";else if(/FZRA|FZDZ/.test(wx))condition="Donan yağış";else if(/RA/.test(wx))condition="Yağmurlu";else if(/DZ/.test(wx))condition="Çisenti";else if(/FG/.test(wx))condition="Sisli";else if(/BR/.test(wx))condition="Puslu";else if(wx&&!["M","NSW","//"].includes(wx))condition="Hava olayı bildirildi";else for(const [code,label] of [["OVC","Kapalı"],["BKN","Çok bulutlu"],["SCT","Parçalı bulutlu"],["FEW","Az bulutlu"],["CLR","Açık"],["SKC","Açık"],["NCD","Bulut tespit edilmedi"]]){if(covers.includes(code)){condition=label;break}}
   rows.push({kind:"station_observation",station:r.station,source:"iem",observed_at:new Date(stamp).toISOString(),temperature_c:t,humidity_percent:humidity,wind_kmh:w!==null&&w>=0&&w<=200?Math.round(w*18.52)/10:null,condition});
 }
 return rows.filter(r=>!rows.some(x=>x.station===r.station&&x.observed_at===r.observed_at&&x.temperature_c!==r.temperature_c));
}
async function directIem(signal){
 const now=new Date(),start=new Date(now.getTime()-86400000),end=new Date(now.getTime()+86400000),p=new URLSearchParams({tz:"Etc/UTC",format:"onlycomma",latlon:"no",elev:"no",missing:"M",trace:"T",direct:"no"});
 for(const s of ["LTAC","LTAD"])p.append("station",s);
 for(const f of ["tmpc","dwpc","sknt","wxcodes","skyc1","skyc2","skyc3","skyc4"])p.append("data",f);
 for(const [i,d] of [[1,start],[2,end]]){p.set("year"+i,d.getUTCFullYear());p.set("month"+i,d.getUTCMonth()+1);p.set("day"+i,d.getUTCDate())}
 p.append("report_type","3");p.append("report_type","4");
 const r=await fetch("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?"+p,{signal,credentials:"omit",cache:"no-store",referrerPolicy:"no-referrer"});
 if(!r.ok)throw Error("IEM unavailable");return parseIemCsv(await r.text());
}

if(typeof module!=="undefined"&&module.exports){module.exports={normalize,parseIemCsv};return}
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
 const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),16000);
 const read=async name=>{try{const r=await fetch(base+name+"?t="+Math.floor(Date.now()/60000),{signal:abort.signal,cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer"});if(!r.ok)return [];const j=await r.json();return j.schema===1&&Array.isArray(j.observations)?j.observations:[]}catch{return []}};
 try{
 const [local,official]=await Promise.all([read("local.json"),read("latest.json")]);
 const rows=[...local,...official];let chosen=null;try{chosen=normalize({schema:1,observations:rows})}catch{}
 // No dependency on scheduled jobs when the repository's last observation is missing or old.
 if(!chosen||chosen.station!=="local"&&Date.now()-Date.parse(chosen.observed_at)>35*60000){
   const backup=new AbortController(),timer=setTimeout(()=>backup.abort(),12000);
   try{rows.push(...await directIem(backup.signal))}catch{}finally{clearTimeout(timer)}
 }
 last=normalize({schema:1,observations:rows});render(last)
 }
 catch{if(last&&Date.now()-Date.parse(last.observed_at)<=90*60000){render(last);body.append(make("p","Yenileme başarısız; son ölçüm gösteriliyor.","current-time"))}else{last=null;unavailable()}}
 finally{clearTimeout(timeout);button.disabled=false;busy=false}
}
button.addEventListener("click",refresh);refresh();
setInterval(()=>{if(last&&Date.now()-Date.parse(last.observed_at)>90*60000){last=null;unavailable()}else if(last&&!busy)render(last)},60000);
setInterval(()=>{if(!document.hidden)refresh()},5*60000);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh()});
})();
