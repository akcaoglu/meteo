const assert=require("node:assert/strict"),{normalizeBackup}=require("./backup.js");
const today="2026-12-14",raw={timezone:"Europe/Istanbul",utc_offset_seconds:10800,daily_units:{temperature_2m_min:"°C",temperature_2m_max:"°C",precipitation_sum:"mm"},daily:{time:[today],temperature_2m_min:[-2],temperature_2m_max:[4],precipitation_sum:[0]}};
assert.equal(normalizeBackup(raw,today)[0].tmin,-2);assert.throws(()=>normalizeBackup(raw,"2026-12-15"));assert.throws(()=>normalizeBackup({...raw,daily:{...raw.daily,temperature_2m_max:[-3]}},today));
