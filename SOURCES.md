# Veri kaynakları

Bu liste başvuru kaynaklarını gösterir; bir kaynağın listede bulunması her gün erişildiği veya kullanıldığı anlamına gelmez. Kullanılan veri, zaman ve erişim sınırlılıkları günlük raporlarda belirtilir.

## Yerel ve bölgesel gözlem ağı

- [APRS.fi](https://aprs.fi/): Ankara ve çevresindeki amatör meteoroloji istasyonlarının erişilebilir güncel ve tarihsel gözlemleri. İstasyonlar kamusal raporlarda anonim kodlarla belirtilir. Çağrı işaretleri ve doğrudan istasyon bağlantıları yayımlanmaz.
- [APRS Track Direct](https://aprs-map.info/): alternatif ham paket arşivi; iki yerel istasyon için 13 Aralık 2026 tarihinde paket erişimi sağlandı. Paket saati ayrıca kalite kontrolünden geçirilir.
- [APRS-IS](https://www.aprs-is.net/Connecting.aspx): doğrudan, yalnız alım amaçlı sürekli veri akışı için aday; sürekli bağlantı henüz kurulmadı.
- [APRS.fi API](https://aprs.fi/page/api) ve [APRS World API](https://aprs.world/api): anahtar gerektiren güncel veri erişimi seçenekleri; tarihsel arşiv veya sürekli çalışma teyit edilmedi.
- [MGM Ankara Bölge Müdürlüğü gözlem şebekesi](https://ankara.mgm.gov.tr/gozlem-sebekesi.aspx): resmi istasyonların kapsamı ve gözlem türleri. Ankara Bölge (17130), Esenboğa (17128/LTAC) ve diğer erişilebilir Ankara istasyonları referans olarak değerlendirilir.
- [Aviation Weather Center](https://aviationweather.gov/): erişilebilen havalimanı METAR gözlemleri. Aynı gözlemin APRS üzerinden aktarımı ayrı kaynak olarak sayılmaz.

Ankara yakın çevresinin yanı sıra Kırıkkale, Bolu ve Eskişehir yönlerindeki aday gözlemler, güncellik ve kalite kontrolüne bağlı olarak bölgesel analizde değerlendirilir. Adayların sürekli veri sağladığı henüz teyit edilmemiştir.

## Tahmin ve bölgesel analiz

- [Meteoroloji Genel Müdürlüğü](https://www.mgm.gov.tr/): resmi tahminler, uyarılar ve erişilebilir radar/uydu verileri.
- [ECMWF](https://www.ecmwf.int/): IFS ve ensemble tahminleri.
- [NOAA NCEP](https://www.ncep.noaa.gov/): GFS ve GEFS.
- [Open-Meteo](https://open-meteo.com/): erişilebilir koordinat bazlı model verileri ve model bilgileri.

Her raporda gerçekten kullanılan ürünlerin bağlantıları, model koşum/geçerlilik zamanları (mevcutsa) ve erişim zamanları belirtilir. Veri kaynaklarının yeniden kullanım şartları gözetilir; kamuya açık erişim, yeniden dağıtım izni olarak yorumlanmaz. İzin doğrulanmadıkça ham veri veya üçüncü taraf grafiklerinin kopyaları yerine kaynak bağlantısı ve özgün analiz yayımlanır.

## Otomatik açık veri toplama

- [Iowa Environmental Mesonet – Türkiye METAR arşivi](https://mesonet.agron.iastate.edu/request/download.phtml?network=TR__ASOS) ([kullanım koşulları](https://mesonet.agron.iastate.edu/disclaimer.php)): LTAC ve LTAD gerçek ölçüm arşivi, kamu malı olarak belirtilen IEM ürünleri. Kaynakta sınırlı kalite kontrolü vardır; yerel gün kapsamı ayrıca sınanır.
- [Open-Meteo](https://open-meteo.com/) ([CC BY 4.0](https://open-meteo.com/en/license)): ECMWF IFS, NOAA GFS ve DWD ICON; ayrı model anlık erişim kayıtları. Model çıktıları gözlem değildir. Ücretsiz amatör, ticari olmayan kullanım.
- [Geçmiş model koşumları](https://open-meteo.com/en/docs/single-runs-api) ve [önceki gün tahminleri](https://open-meteo.com/en/docs/previous-runs-api): geriye dönük bağımsız araştırma adayı; fiili erişim teyit edilmeden kullanılmaz.
- [NOAA GHCNh](https://www.ncei.noaa.gov/access/search/datasets/global-historical-climatology-network-hourly/) ve [MADIS](https://madis-data.ncep.noaa.gov/): ilave gözlem ve kalite kontrolü araştırma kaynakları; otomatik alım henüz kurulmadı.

Aviation Weather Center METAR JSON API, IEM arşivine ek olarak son 96 saat için denenir. İki sağlayıcıda aynı istasyon ve zaman aynı gözlemdir; kabul edilmiş günlük kayıt değiştirilmez.

## Son gerçek ölçüm

[NOAA Aviation Weather Center](https://aviationweather.gov/data/api/) ve [IEM](https://mesonet.agron.iastate.edu/) METAR gözlemleri. Ölçüm konumu ve zamanı gösterilir, 90 dakikadan eski veri gizlenir. Nem çiy noktasından hesaplanır. Model verisi canlı ölçüm yerine kullanılmaz. GitHub Actions 15 dakikada bir veri almayı dener; ziyaretçi tarayıcısı yayımlanan kayıtları beş dakikada bir okur. Yerel gözlem ancak gerçek ölçüm zamanı ve yeniden kullanım uygunluğu doğrulanırsa ayrı anonim kayıt olarak eklenir.

- [Ankara Bölge WMO 17130](https://meteostat.net/en/station/17130): [Meteostat ve veri sağlayıcıları](https://meteostat.net/docs/providers), [CC BY 4.0](https://meteostat.net/docs/license). Saatlik istasyon verilerinde yalnız açıkça gözlemsel kaynak etiketi kabul edilir, model dolgusu reddedilir. Veriler yerel gün için örneklenmiş uç değerlere dönüştürülür; Çankaya yerine kullanılmaz. [MGM resmi uyarıları](https://www.mgm.gov.tr/).

Ankara ağının genişletilmesi: [MGM Ankara gözlem şebekesi](https://ankara.mgm.gov.tr/gozlem-sebekesi.aspx) (istasyon keşfi), [NOAA ISD](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database), [Meteostat veri sağlayıcıları](https://meteostat.net/docs/providers) (CC BY 4.0, model dolgusu dışlanır), [IEM METAR](https://mesonet.agron.iastate.edu/request/download.phtml). MGM ölçüm verileri için [kullanım şartları](https://mgm.gov.tr/site/yasal-uyari.aspx) dikkate alınır.
