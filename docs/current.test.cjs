const assert=require("node:assert/strict"),{normalize}=require("./current.js");
const now=Date.UTC(2026,11,13,16,30),raw={current_units:{temperature_2m:"°C",apparent_temperature:"°C",relative_humidity_2m:"%",wind_speed_10m:"km/h"},current:{time:now/1000,temperature_2m:2,apparent_temperature:-1,relative_humidity_2m:92,weather_code:71,wind_speed_10m:6}};
assert.equal(normalize(raw,now).condition,"Hafif kar");assert.equal(normalize(raw,now).temperature,2);
assert.throws(()=>normalize(raw,now+91*60000));assert.throws(()=>normalize({...raw,current:{...raw.current,temperature_2m:null}},now));assert.equal(normalize({...raw,current:{...raw.current,weather_code:999}},now).condition,"Hava durumu bilgisi yok");
console.log("Current weather normalization checks passed");
