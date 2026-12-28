# Tahmin yöntemi

Sürüm 2.3, 28 Aralık 2026. METEO deneysel, amatör bir projedir; resmi meteoroloji hizmeti değildir.

## Noktalar

- **Çankaya** (39,90 K 32,85 D): kamuya açık ölçüm yoktur. Tahmin, modellerin düzeltilmemiş ortancasıdır. Başarısı ölçülemez ve ölçülmüş gibi gösterilmez.
- **Ankara Bölge** (WMO 17130, Keçiören): Çankaya noktasına yaklaşık 6 km uzaktaki resmi istasyon. Tahmin kendi ölçümleriyle düzeltilir ve sınanır.
- **Esenboğa** (LTAC): havalimanı, yaklaşık 28 km. Tahmin kendi ölçümleriyle düzeltilir ve sınanır.

Bir istasyonda öğrenilen düzeltme başka noktaya taşınmaz. Esenboğa ile kent merkezinin gece sıcaklığı sapmaları farklıdır.

## Günlük akış

1. Altı modelin (ECMWF IFS, ECMWF AIFS, NOAA GFS, DWD ICON, CMC GEM, UKMO) günlük değerleri ve üç topluluk sisteminin (ECMWF, GEFS, ICON-EPS) üyeleri Open-Meteo'dan alınır. 05.00'ten önce tahmin üretilmez.
2. İstasyon ölçümleri yenilenir, düzeltme yeniden sınanır.
3. Üç nokta için D+1…D+7 tahmini üretilir. Bugün (D+0) bilgi olarak gösterilir, puanlanmaz.
4. Kayıt depoya yazılır, site yayımlanır.

Yayımlanan özgün tahmin değiştirilmez. Yöntem gün içinde değişirse ayrı bir güncelleme eklenir; puanlamada özgün kayıt kullanılır.

UKMO ve ICON yedinci günü kapsamaz; o gün kalan modellerle hesaplanır.

## Düzeltme

Kod: [calibration.py](verification/calibration.py). Her istasyon, gün sayısı ve sıcaklık türü için ayrı yapılır.

1. Her modelin hatası, yakın geçmiş ile geçen yılın aynı döneminden hesaplanır. En az 15 hata gerekir. Pencere uzunlukları istasyona göre değişir ve `data/learning/method.json` dosyasındadır.
2. Ortalama sapma, örnek sayısına göre daraltılıp modelden çıkarılır.
3. Düzeltilmiş modeller, hata varyanslarının tersiyle (veya tersinin karesiyle) ağırlıklandırılıp ortalanır. En az iki model gerekir.

**Geçmiş veri.** Open-Meteo Previous Runs arşivi, modellerin o tarihlerde gerçekten verdiği tahminleri saklar. Bu arşiv yalnız düzeltme ve sınama için `data/backtest` altında tutulur, yayımlanmış METEO tahmini sayılmaz.

**Sıralı sınama.** Son 365 günün her biri, yalnız o gün bilinebilecek ölçümlerle yeniden tahmin edilir. Ölçüm gecikmesi 17130 için 6, LTAC için 1 gün alınır. Düzeltme ancak şu koşullarda açıktır:

- en az 120 sınama günü,
- eski yöntemden (üç model ortancası) en az %2 düşük ortalama mutlak hata,
- son 60 örnekte eski yöntemin hatasını %10'dan fazla aşmamak.

Koşul bozulursa model ortancasına dönülür. Karar her gün otomatik yenilenir.

## Aylık yöntem yarışması

Kod: [contest.py](verification/contest.py). Her ayın 3'ünde, sınama seti yenilendikten sonra çalışır.

- **Sıcaklık.** 16 sabit aday vardır: pencere 45, 60, 90 veya 120 gün; mevsim ±20 veya ±30 gün; ağırlık üssü 1 veya 2. En iyi aday yalnız eski günlerle seçilir, sonra seçimde kullanılmayan son 180 günde yürürlükteki ayarla karşılaştırılır.
- **Don olasılığı.** Üç hesap son bir yılda Brier skoruyla karşılaştırılır: topluluk payı, istasyondaki geçmiş hatalar ve ikisinin ortalaması. Topluluk üyelerinin geçmiş arşivi bulunmadığından yerine aynı düzeltmeyle kaydırılmış altı modelin payı kullanılır.
- **Değişim kuralı.** Kazanç sıcaklıkta en az %1, don olasılığında en az %3 olmalıdır. Ayrıca haftalık bloklarla yapılan yeniden örneklemede kazancın alt %5 sınırı sıfırın üstünde kalmalıdır. İki koşul birlikte sağlanmazsa hiçbir şey değişmez.
- Her yarışmanın sonucu, değişiklik olmasa da kaydedilir ve sitede gösterilir.

Yürürlükteki ayar geçmiş veride seçildiği için, sitedeki bir yıllık sınama sonucu biraz iyimser olabilir. Asıl ölçü, yayımlanan tahminlerin karnesidir. Aday listesi ve kural sonuçlara bakılarak değiştirilmez; değişirse sürüm notuna yazılır.

## Aralık, olasılık ve etiketler

- **Sıcaklık aralığı.** İstasyonlarda sınama hatalarının %10 ve %90 değerleridir. Çankaya'da yalnız modellerin en düşük ve en yüksek değeridir, olasılık anlamı taşımaz.
- **Yağış olasılığı.** Günde en az 1 mm veren topluluk üyelerinin payı. Her sistemin payı eşit ağırlıkla ortalanır.
- **Don olasılığı.** En düşük sıcaklığı 0 °C altında veren topluluk üyelerinin payı; istasyonlarda üyeler, sıcaklık tahminine uygulanan düzeltme kadar kaydırılır. Yarışma başka bir hesabı seçerse o istasyonda o kullanılır; topluluk payı `frost_probability_ensemble` alanında ayrıca saklanır.
- **Yağış türü.** Kar suyu eşdeğerinin toplam yağıştaki payı: %70 ve üstü kar, %20–70 karla karışık, altı yağmur.
- **Gece don.** En düşük sıcaklık 0 °C altındaysa yazılır. Üyelerin yarısından azı aynı görüşteyse "olası" denir.

Yağış olasılığı kalibre edilmemiştir; istasyon raporlarındaki toplamlarla puanlanır. Düzeltme, yeterli yağışlı gün birikince değerlendirilecektir.

## Ölçüm kalitesi

- Yerel gün 00.00–24.00 (Europe/Istanbul), en az 20 saat dilimi ve en çok 3 saat boşluk.
- NOAA kalite kontrolünden geçmeyen değerler, model dolgusu ve kaynağı bilinmeyen değerler alınmaz.
- Üç saat içindeki iki komşusundan da aynı yönde en az 7 °C sapan tek ölçüm atılır. Örnek: 7 Aralık 2026 saat 09.00'da 17130'un 19,1 °C kaydı.
- Günlük uç değerler saatlik kayıtlardan hesaplanır; cihazın kesintisiz ölçtüğü uçlardan az farklı olabilir.
- Kabul edilmiş günlük kayıt korunur.

### İstasyon raporları

Kod: [synop_collect.py](verification/synop_collect.py). 17130 ve Esenboğa'nın üç saatlik SYNOP raporları NOAA'dan, Esenboğa'nın eksikleri DWD'den alınır.

- **Geçici sıcaklık.** Günün raporları ile raporlardaki en düşük ve en yüksek değer birlikte kullanılır. Yalnız 12.00 ve 15.00 raporu eksik olabilir; o saatleri akşam raporundaki en yüksek değer kapsar. En düşük değer önceki akşamın 21.00–24.00 arasını da kapsar; hava gece yarısından sonra soğumadıysa kullanılmaz. Saatlik kayıt gelince geçici değerin yerini alır.
- **Öğrenmeye girmez.** Cihazın uç değeri ile saatlik örneklerin uç değeri aynı şey değildir. Ölçümün daha erken gelmesi sınamada sıcaklık hatasını azaltmadı; bu yüzden geçici günler yalnız karnede kullanılır.
- **Yağış.** 6 ve 12 saatlik toplamlar, bir gün önce 21.00'den o gün 21.00'e kadar birleştirilir. Tahmin 00.00–24.00 içindir; üç saatlik kayma puanlamada küçük bir hata kaynağıdır. Parça eksikse gün puanlanmaz.

### Denenen kaynaklar

[candidates.py](verification/candidates.py), arşivi bulunamayan kaynakları (ECMWF AIFS ENS, NOAA AIGEFS, CMC GEPS, DWD MOSMIX) her gün kaydeder ve aynı günlerde yayımlanan tahminle karşılaştırır. Tahmine girmezler. Sonuç için en az 60 gün, yağışta ayrıca 15 yağışlı gün aranır. MOSMIX'in yağış olasılığı 09.00–09.00 içindir.

## Kesintiye karşı koruma

- Canlı veri işi, bugünün tahmini yoksa günlük akışı, site geride kaldıysa yayını başlatır.
- Veri kesilirse [health.py](verification/health.py) GitHub'da tek bir kayıt açar, düzelince kapatır.
- Bugünün raporu yoksa site, etiketli geçici bir Open-Meteo tahmini gösterir. Bu değer arşive ve puana girmez.
- GitHub zamanlaması gecikebilir. Kesin saat için [dış zamanlayıcı](ops/README.md) kullanılır.

## Sınırlar

Saatlik ölçümler, model çözünürlüğü ve istasyon çevresi hata kaynağıdır. Geçmiş başarı gelecekteki başarıyı garanti etmez. MGM verileri [kullanım şartları](https://mgm.gov.tr/site/yasal-uyari.aspx) nedeniyle yeniden yayımlanmaz.
