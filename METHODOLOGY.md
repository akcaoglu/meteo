# Tahmin metodolojisi

METEO, tahminleri ve gerçekleşen ölçümleri karşılaştıran deneysel, amatör bir meteoroloji projesidir; resmi meteoroloji hizmeti değildir.

Sürüm 0.7 — 13 Aralık 2026. Standart veri sözleşmesi ve deterministik doğrulama altyapısı eklenmiştir; sürekli veri erişimi ve tahmin becerisi henüz doğrulanmamıştır. Raporlarda gerçekten kullanılan kaynak ve yöntemler ayrıca belirtilir.

## Kapsam

Ankara ve özellikle yerel istasyon ağının temsil ettiği alanlar için günlük, yedi günlük tahmin. Takvim günleri Europe/Istanbul saat diliminde 00.00–24.00 olarak tanımlanır. Yerel mikroklima farklılıkları kent geneline otomatik olarak genellenmez.

## Gözlemler ve kalite kontrolü

Yerel APRS meteoroloji istasyonlarının güncel, günlük, haftalık, aylık ve yıllık serileri kullanılabildiği ölçüde incelenir. İstasyon konumu, rakımı, ölçüm zamanı, güncellik, sensör koşulları, birimler ve basınç referansı kontrol edilir. Erişilemeyen değerler eksik olarak işaretlenir; yinelenen paketler, sayaç sıfırlamaları, uç değerler ve veri boşlukları değerlendirilir. Basınç değişimleri 1, 3, 6, 12 ve 24 saatlik aralıklarda yeterli veri olduğunda hesaplanır. Sıcaklık, nem, çiy noktası, rüzgar ve yağış birlikte yorumlanır. Tarihsel seriler mevsimsel bağlam ve olası yerel sapmalar için kullanılır; tek yıllık seri iklim normali olarak sunulmaz.

## Gözlem ağının genişletilmesi

Ankara merkezinden yaklaşık 50 km içindeki sabit meteoroloji istasyonları yerel gözlem adayıdır; 50–200 km çevresindeki istasyonlar hava akışı ve cephelerin bölgesel gelişimi için değerlendirilir. Yeni adaylar periyodik olarak araştırılır. Bir istasyonun WX sembolüyle işaretlenmesi, gerçek ve güvenilir dış hava ölçümü yaptığını kanıtlamaz. Son ölçüm zamanı, 24 saatlik ve haftalık süreklilik, sensör koşulları ve bağımsız referanslarla uyum parametre bazında kontrol edilir. Üç saatten eski veri anlık gözlem olarak kullanılmaz; 24 saatten eski veri yalnız tarihsel bağlamda değerlendirilir. Cihaz içi sıcaklık, farklı basınç referansı, hareketli istasyon, yinelenen veya model kökenli yayın ayrıştırılır. Bölgesel gözlemler Ankara'nın yerel sıcaklığına doğrudan ortalanmaz. MGM istasyonları ve erişilebilen havalimanı METAR gözlemleri bağımsız referans olarak değerlendirilir; aynı verinin farklı ağlardan tekrarı bağımsız gözlem değildir. Adayların fiili veri erişimi ve performansı henüz doğrulanmamıştır.

Kamusal raporlarda amatör istasyonlar sabit anonim kodlarla gösterilir; çağrı işaretleri, doğrudan istasyon bağlantıları ve gereksiz kesin konum bilgileri yayımlanmaz. Kaynak ağına genel atıf yapılır.

## Yerel gözlemlerin tahmine katkısı

APRS gözlemleri ilk araştırma adımıdır. Ana web grafikleri erişilemediğinde meşru alternatif arşivde son paketler ve sayfalanmış geçmiş incelenir. Paket zamanı, alım zamanı ve erişim zamanı ayrılır; UTC ve TSİ dönüştürülür. Zaman uyumsuzluğu ölçüm bazlı skoru engeller; alım sırasına göre eğilim yalnız nitel bağlam olarak işaretlenir. [Paket çözümleyici](verification/aprs_weather.py) birimleri dönüştürür, yinelenen kayıtları ayıklar, zaman uygunluğunu kontrol eder. Ham paketler özel çalışma alanında kalır. Her rapor yerel verinin kullanılıp kullanılmadığını ve tahmine etkisini belirtir. Yerel gözlem öncesi aynı koşuma ait model tahmini saklanır; ölçüm geldiğinde iki tahmin aynı örneklemde karşılaştırılır. İlk günden gözleme dayalı bir sayısal düzeltme varsayılmaz.

## Bölgesel modeller ve tahmin

MGM, erişilebilir ECMWF IFS/ENS, GFS/GEFS ve diğer güvenilir model çıktıları ile radar, uydu ve sinoptik analizler karşılaştırılır. Model başlangıç ve tahmin geçerlilik zamanları ayrılır; aynı modelin farklı servislerden sunulması bağımsız kanıt sayılmaz. İlk 24 saatte güncel gözlemler ve kısa vadeli model/radar analizi; 2–3 günde sinoptik ve sayısal modeller; 4–7 günde olasılıksal model dağılımları ve alternatif senaryolar önem kazanır. Sabit, doğrulanmamış model ağırlıkları kullanılmaz. Yerel kalibrasyon ancak yeterli geçmiş gözlem ve bağımsız doğrulama varsa uygulanır.

Yağış türü için yüzey sıcaklığına ek olarak erişilebiliyorsa düşey sıcaklık profili, yaş termometre sıcaklığı, yağış şiddeti ve yüzey koşulları değerlendirilir. Don, buzlanma ve sis olasılığı ayrıca ele alınır. Sayısal yağış olasılıkları doğrulanabilir kaynak veya tanımlı ensemble hesabına dayanır; bunlar yoksa nitel belirsizlik belirtilir.

## Raporlama

Her raporda yayın ve veri zamanları, temel beklenti, son gözlemler, yedi günlük min/max sıcaklık, yağış türü ve olasılığı, mümkünse miktarı, rüzgar, güven düzeyi ve kritik riskler yer alır. İlk 24–48 saat ayrıntılandırılır. Model uyuşmazlığı, kaynak erişim sorunları ve önceki tahmine göre değişimler açıklanır. Resmi MGM uyarıları bağımsız yorumlardan ayrı verilir.

## Doğrulama ve değişiklik yönetimi

[Doğrulama ilkeleri](verification/README.md) uyarınca tahminler eşleşen zaman ve konumdaki gözlemlerle karşılaştırılır. Sonuçları iyileştirdiği gösterilmedikçe yeni kalibrasyon yöntemi üretime alınmaz. Yöntem değişiklikleri tarih ve gerekçeyle kaydedilir. Rapor düzeltmeleri özgün tahminin izini korur.

## Standart veri ve sayısal doğrulama

[Veri sözleşmesi](data/README.md) ve [Python doğrulama motoru](verification/build.py) kullanılır. Birincil sabit anonim istasyon A yerel karşılaştırma hedefidir; istasyon B ve diğer gözlemler destekleyicidir, A yerine sessizce geçirilmez. Alan tahmini ile tek nokta ölçümü arasındaki temsil hatası dikkate alınır. D+1…D+7 yerel takvim günleri ayrı kaydedilir. 13 Aralık deneme raporu standart zaman eşleşmesine uygun olmadığından puanlanmaz. Olasılık, yağış ≥1 mm/gün veya don min <0 °C olay tanımıyla eşleşmiyorsa sayısal skor hesaplanmaz. İleri-zaman testinde ölçümün kullanılabilirlik zamanı denetlenir. Kalibrasyon adayları yeterli bağımsız veri ve ayrı inceleme olmadan yürürlüğe girmez. [Yöntem değişiklikleri](CHANGELOG.md).

## Sınırlılıklar

APRS verilerine, model ve gözlem kaynaklarına sürekli erişim garanti değildir. Ölçüm hatası, temsil hatası, model çözünürlüğü ve değişen atmosferik koşullar özellikle uzun tahmin ufkunda belirsizlik doğurur. Bu deneysel çalışma resmi uyarıların yerine geçmez.

## Bağımsız referans ağı

Her gün GitHub Actions, IEM'den son yaklaşık 30 günlük METAR sıcaklık ölçümlerini alır; LTAC ve LTAD için ayrı yerel takvim günü özeti üretir. En az 22 saat kutusu ve gün sınırları dahil en çok 2,5 saat boşluk şartı uygulanır. Aynı zamandaki çelişkili ölçümler dışlanır; günlük uç değerler örneklenmiş uçlardır, cihazın kesintisiz ekstremi değildir. Yağış ölçümü yoksa sıfır yağış varsayılmaz. Kabul edilmiş günlük kayıt korunur. İlk erişim zamanı geriye alınmaz.

ECMWF IFS, GFS ve ICON için Çankaya genel konumunda ve her iki havalimanında D+1…D+7 model çıktıları günlük erişim zamanında kaydedilir. Koşum başlangıcı API tarafından doğrulanamıyorsa null bırakılır. Aynı gün ilk geçerli kayıt korunur. Havalimanı tahminleri yalnız kendi istasyonlarının ölçümleriyle sınanır; Çankaya veya APRS birincil başarı puanına karıştırılmaz. Model karşılaştırmasında hem model başına n hem üç modelin ortak örnekleminde MAE gösterilir. Geriye dönük gözlem alımı, geriye dönük tahmin uydurmak için kullanılmaz. Yeniden analiz gerçek gözlem sayılmaz. [Kaynaklar](SOURCES.md).

## Otomatik günlük yayın (0.9)

GitHub Actions 06.17 TSİ hedefiyle veri alır, erişilebilen aynı gün model değerlerinin medyanından günlük tahmin üretir ve doğrulama hesaplarını çalıştırır. 07.17 ve 12.17 yedek çalışmaları yeni günün tahmini yoksa yeniden dener; özgün tahmini değiştirmez. Tek modelde model aralığı verilmez. Olasılık ve gözlem uydurulmaz; otomatik tahminde yerel ölçüm yoksa açıkça belirtilir. Model doğrulaması ve Çankaya doğrulaması ayrı kalır. Pages, tamamlanan veri akışından güncel ana dalı yayımlar. Ayrı günlük araştırma yalnız yerel ölçüm ve ek değerlendirme sağlayabilir; özgün tahminin yerine geçmez. PVE kullanılmaz.

## Güncel gerçek gözlem paneli

Yalnız ölçüm zamanı doğrulanmış, 90 dakikayı aşmamış gerçek istasyon verisi. Yerel anonim ölçüm önceliklidir; yoksa Etimesgut veya Esenboğa METAR ölçümü konumu belirtilerek gösterilir. Havalimanı ölçümü Çankaya ölçümü olarak sunulmaz. Tahmin verisi bu panele girmez. GitHub zamanlaması kesin değildir; eskimiş veri tarayıcıda reddedilir.

## Otonom öğrenme (1.2)

ChatGPT görevi tahmin, veri toplama veya yayın için gerekli değildir. GitHub Actions günlük veri alır, adaptive.py ile hedef/ufuk/değişken ve aynı model kümesi için ayrı aday eğitir; son 240 günlük dönemden en çok 90 önceki eşleşme kullanılır. Yalnız tahminin erişim anından önce erişilen ölçüm eğitimde kullanılabilir. En az 30 eğitim ve 30 sıralı test örneği gerekir. Ters MAE ağırlıkları eşit ağırlığa doğru daraltılır; medyan artık sapması daraltılıp ±3°C ile sınırlandırılır. Adayın ortak örneklem MAE kazancı en az 0,15°C ve %5, son 15 örnekte bozulma yok, sistematik ve en büyük hata sınırları korunur. Her gün yeniden sınanır; başarısızsa medyana döner. Bu ileri-zaman aday testi, gerçek üretim başarı serisinin yerine geçmez. Kalibrasyon hedefe özgüdür; Ankara Bölge ve havalimanları Çankaya'ya transfer edilmez. Önceki tahminler değişmez. Yağış miktarı için medyan korunur, olasılık kalibrasyonu yapılmaz. Referans tahminleri ayrıca saklanır. Özgün model dağılımı ayrı alanlarda tutulur. Merkezi gözlem kaynağı Meteostat (CC BY 4.0) yalnız tanınan gözlemsel sağlayıcı kodlarıyla kullanılır; model dolgusu ve bilinmeyen kaynaklar dışlanır. MGM resmi uyarı bağlantısı korunur, içerik otomatik yeniden yayımlanmaz.

Yetkili özel yerel paket kaynağı için isteğe bağlı GitHub Actions secret arayüzü (METEO_LOCAL_FEED, METEO_LOCAL_CALL, METEO_LOCAL_REUSE_OK) bulunur. Yoksa normal sistem çalışır, yerel ölçüm kullanılmaz. Paket kaynağının ölçüm zamanı ve alım zamanı ayrı doğrulanır. Ham paket/kimlik/özel URL log veya depoya yazılmaz. Günlük ölçüm kapsama şartı, canlı veri için 90 dakika sınırı. Üretimde fiilen yayımlanmış düzeltilmiş tahminler ayrıca medyanla aynı örneklemde karşılaştırılır.

## Yayın kesintisine karşı koruma

GitHub Actions gecikirse, sayfa bugünün arşivli raporu eksik olduğunda Open-Meteo'nun güncel yedi günlük model tahminini geçici ve açıkça etiketli gösterir. Bu değerler METEO arşivine veya başarı skoruna girmez. Canlı ölçümde depo güncel değilse IEM METAR arşivine doğrudan tarayıcıdan erişim denenir; 90 dakika sınırı değişmez. Canlı toplama işi, saat 06.00 sonrasında günlük özgün rapor yoksa ve başka referans işi çalışmıyorsa günlük akışı yeniden tetiklemeyi dener. Günlük iş ek yedek saatlerde çalışır. GitHub ve dış veri servislerinin kullanılabilirliği garanti değildir.

## Ankara gözlem ağı

Ankara'nın 25 ilçesi kapsam hedefidir. NOAA ISD istasyon kataloğu, Ankara ve yakın çevresindeki koordinat kutusu ve bilinen istasyon kodları ile otomatik taranır. Meteostat saatlik arşivi yalnız gözlemsel sağlayıcı kodlarıyla; NOAA ISD yalnız kabul edilen kalite bayraklarıyla; IEM METAR fiziksel sınır ve istasyon kontrolüyle alınır. Her parametreye kaynak ve zaman damgası eklenir. Model ve yeniden analiz değerleri ölçüm değildir. Günlük sıcaklık doğrulaması için en az 22 saat dilimi, en fazla 2,5 saat boşluk şartı vardır. Eksik yağış aralıkları toplanmaz. Gözlem konumu ve model koordinatı aynı olmalıdır; bölgesel ölçümler Çankaya ölçümü yerine kullanılmaz. MGM kamuya açık istasyon bilgileri kaynak keşfinde kullanılır, ölçüm verileri izin olmaksızın yeniden yayımlanmaz. Özel APRS kimlikleri yayımlanmaz.

Ağ taramasında doğrudan AWC METAR ve tek parametreli IEM arşivi ek yedektir. NOAA GHCN-Daily raporları ayrı arşivlenir; rapor günü tanımı doğrulanmadığı için İstanbul yerel gün doğrulamasına dahil edilmez. Kaynak başarısızlığında önceki kalite kontrollü ölçümler korunur. 25 ilçe tablosu aday bağlantıları gösterir; istasyon konumu bir ilçenin tamamını temsil etmez.
