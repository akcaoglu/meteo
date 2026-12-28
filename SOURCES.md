# Veri kaynakları

| Kaynak | Kullanım | Koşul |
|---|---|---|
| [Open-Meteo Forecast](https://open-meteo.com/en/docs) | Altı modelin günlük değerleri | [CC BY 4.0](https://open-meteo.com/en/license), ticari olmayan ücretsiz kullanım |
| [Open-Meteo Ensemble](https://open-meteo.com/en/docs/ensemble-api) | Yağış ve don olasılığı | Aynı |
| [Open-Meteo Previous Runs](https://open-meteo.com/en/docs/previous-runs-api) | Geçmiş model tahminleri, yalnız sınama ve düzeltme | Aynı |
| [NOAA GHCNh](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) | 17130 ve diğer istasyonların saatlik ölçümleri | NOAA NCEI açık verisi |
| [NOAA SYNOP](https://tgftp.nws.noaa.gov/SL.us008001/DF.an/DC.sflnd/DS.synop/) | 17130 ve Esenboğa'nın üç saatlik istasyon raporları: yağış ve geçici günlük sıcaklık | NOAA kamuya açık sunucusu |
| [DWD Open Data](https://opendata.dwd.de/weather/weather_reports/synoptic/international/) | Esenboğa raporlarının yedeği; MOSMIX nokta tahmini, yalnız deneme | Kaynak: Deutscher Wetterdienst, [koşullar](https://www.dwd.de/copyright) |
| Open-Meteo Ensemble: ECMWF AIFS ENS, NOAA AIGEFS, CMC GEPS | Yalnız deneme, tahmine girmez | Yukarıdaki Open-Meteo koşulları |
| [NOAA GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | Günlük raporlar, ayrı arşiv; gün tanımı farklı olabileceği için puanlanmaz | NOAA NCEI açık verisi |
| [Meteostat](https://meteostat.net/) | İkincil saatlik ölçüm; model dolgusu dışlanır | [CC BY 4.0](https://meteostat.net/docs/license) |
| [IEM](https://mesonet.agron.iastate.edu/request/download.phtml?network=TR__ASOS) ve [NOAA AWC](https://aviationweather.gov/data/api/) | Esenboğa METAR, canlı panel | [IEM koşulları](https://mesonet.agron.iastate.edu/disclaimer.php) |

## Denenip eklenmeyenler (28 Aralık 2026)

Bir yıllık sıralı sınamada hatayı azaltmayan modeller: ECMWF IFS 9 km, ARPEGE (Avrupa ve küresel), CMA GRAPES, AIGFS. JMA GSM, GraphCast ve KMA GDPS'de tutarlı kazanç görülmedi; son ikisinin verisi azdı. ICON-EU, kullanılan ICON serisinin içinde zaten vardır.

Google WeatherNext 2'nin güncel tahminleri ayrı kullanım koşullarına bağlı olduğu, OGIMET'in koşulları doğrulanamadığı için kullanılmaz.

NOAA ISD'nin yerini GHCNh almıştır. Ağ taramasında yalnız eski istasyon kataloğu istasyon bulmak için okunur.

[MGM](https://www.mgm.gov.tr/) resmi tahmin ve uyarıların kaynağıdır. İzin olmadan verisi yeniden yayımlanmaz, yalnız bağlantı verilir.
