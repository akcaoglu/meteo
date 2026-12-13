"use strict";
(function(){
const conditions={0:"Açık",1:"Az bulutlu",2:"Parçalı bulutlu",3:"Çok bulutlu",45:"Sisli",48:"Kırağılı sis",51:"Hafif çisenti",53:"Çisenti",55:"Yoğun çisenti",56:"Hafif donan çisenti",57:"Donan çisenti",61:"Hafif yağmur",63:"Yağmurlu",65:"Kuvvetli yağmur",66:"Hafif donan yağmur",67:"Donan yağmur",71:"Hafif kar",73:"Karlı",75:"Yoğun kar",77:"Kar taneleri",80:"Hafif sağanak",81:"Sağanak",82:"Kuvvetli sağanak",85:"Hafif kar sağanağı",86:"Kuvvetli kar sağanağı",95:"Gök gürültülü sağanak",96:"Dolu ihtimalli sağanak",99:"Kuvvetli dolulu sağanak"};
const valid=x=>typeof x==="number"&&Number.isFinite(x);
function normalize(raw,now=Date.now()){
 const c=raw.current,u=raw.current_units;
 if(!c||!u||!valid(c.time)||u.temperature_2m!=="°C"||!valid(c.temperature_2m)||c.temperature_2m< -80||c.temperature_2m>65)throw Error("invalid temperature");
 const age=now-c.time*1000;if(age< -20*60000||age>90*60000)throw Error("stale");
 return {time:c.time,temperature:c.temperature_2m,condition:conditions[c.weather_code]||"Hava durumu bilgisi yok",feels:u.apparent_temperature==="°C"&&valid(c.apparent_temperature)?c.apparent_temperature:null,humidity:u.relative_humidity_2m==="%"&&valid(c.relative_humidity_2m)&&c.relative_humidity_2m>=0&&c.relative_humidity_2m<=100?c.relative_humidity_2m:null,wind:u.wind_speed_10m==="km/h"&&valid(c.wind_speed_10m)&&c.wind_speed_10m>=0?c.wind_speed_10m:null}
}
if(typeof module!=="undefined"&&module.exports){module.exports={normalize};return}
const body=document.getElementById("current-body"),button=document.getElementById("current-refresh");
if(!body||!button)return;
const make=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const format=(v,unit)=>valid(v)?v.toLocaleString("tr-TR",{maximumFractionDigits:1})+unit:"—";
const endpoint="https://api.open-meteo.com/v1/forecast?latitude=39.90&longitude=32.85&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&timezone=Europe%2FIstanbul&timeformat=unixtime&forecast_days=1";
let last=null,busy=false;
function render(v){
 const main=make("div",undefined,"current-main");main.append(make("strong",format(v.temperature,"°C")),make("span",v.condition,"current-condition"),make("span","Veri zamanı: "+new Date(v.time*1000).toLocaleString("tr-TR",{timeZone:"Europe/Istanbul",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+" TSİ","current-time"));
 const facts=make("div",undefined,"current-facts");for(const [name,value] of [["Hissedilen",format(v.feels,"°C")],["Nem",format(v.humidity,"%")],["Rüzgar",format(v.wind," km/sa")]]){const fact=make("div",undefined,"current-fact");fact.append(make("small",name),make("strong",value));facts.append(fact)}
 const heading=make("div",undefined,"current-weather-head");heading.append(main);if(typeof weatherIcon==="function")heading.append(weatherIcon(v.condition,true));body.replaceChildren(heading,facts);
}
async function refresh(){
 if(busy)return;busy=true;button.disabled=true;
 const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),12000);
 try{const r=await fetch(endpoint,{signal:abort.signal,cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer"});if(!r.ok)throw Error("http");last=normalize(await r.json());render(last)}
 catch{if(last&&Date.now()-last.time*1000<=90*60000){render(last);body.append(make("p","Yenileme başarısız; son alınan değerler gösteriliyor.","muted"))}else{body.replaceChildren(make("p","Güncel hava bilgisi şu anda alınamıyor. Günlük tahmin aşağıda.","muted"))}}
 finally{clearTimeout(timeout);button.disabled=false;busy=false}
}
button.addEventListener("click",refresh);refresh();setInterval(()=>{if(!document.hidden)refresh()},15*60000);
})();
