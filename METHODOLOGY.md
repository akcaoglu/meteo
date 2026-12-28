# Tahmin yöntemi

Sürüm 2.0, 28 Aralık 2026. METEO deneysel, amatör bir projedir; resmi meteoroloji hizmeti değildir.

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

1. Her modelin hatası, son 60 gün ile geçen yılın aynı döneminin ±20 gününden hesaplanır. En az 15 hata gerekir.
2. Ortalama sapma, örnek sayısına göre daraltılıp modelden çıkarılır.
3. Düzeltilmiş modeller, hata varyanslarının tersiyle ağırlıklandırılıp ortalanır. En az iki model gerekir.

**Geçmiş veri.** Open-Meteo Previous Runs arşivi, modellerin o tarihlerde gerçekten verdiği tahminleri saklar. Bu arşiv yalnız düzeltme ve sınama için `data/backtest` altında tutulur, yayımlanmış METEO tahmini sayılmaz.

**Sıralı sınama.** Son 365 günün her biri, yalnız o gün bilinebilecek ölçümlerle yeniden tahmin edilir. Ölçüm gecikmesi 17130 için 6, LTAC için 1 gün alınır. Düzeltme ancak şu koşullarda açıktır:

- en az 120 sınama günü,
- eski yöntemden (üç model ortancası) en az %2 düşük ortalama mutlak hata,
- son 60 örnekte eski yöntemin hatasını %10'dan fazla aşmamak.

Koşul bozulursa model ortancasına dönülür. Karar her gün otomatik yenilenir. Pencere uzunluğu ve ağırlık yöntemi 2024–2025 verisiyle seçilmiş, 2026 verisiyle sınanmıştır.

## Aralık, olasılık ve etiketler

- **Sıcaklık aralığı.** İstasyonlarda sınama hatalarının %10 ve %90 değerleridir. Çankaya'da yalnız modellerin en düşük ve en yüksek değeridir, olasılık anlamı taşımaz.
- **Yağış olasılığı.** Günde en az 1 mm veren topluluk üyelerinin payı. Her sistemin payı eşit ağırlıkla ortalanır.
- **Don olasılığı.** En düşük sıcaklığı 0 °C altında veren üyelerin payı. İstasyonlarda üyeler, sıcaklık tahminine uygulanan düzeltme kadar kaydırılır.
- **Yağış türü.** Kar suyu eşdeğerinin toplam yağıştaki payı: %70 ve üstü kar, %20–70 karla karışık, altı yağmur.
- **Gece don.** En düşük sıcaklık 0 °C altındaysa yazılır. Üyelerin yarısından azı aynı görüşteyse "olası" denir.

Olasılıklar henüz kalibre edilmemiştir. Don olasılığı Brier skoruyla izlenir. Yağış, güvenilir yerel gün toplamı bulunmadığı için puanlanmaz.

## Ölçüm kalitesi

- Yerel gün 00.00–24.00 (Europe/Istanbul), en az 20 saat dilimi ve en çok 3 saat boşluk.
- NOAA kalite kontrolünden geçmeyen değerler, model dolgusu ve kaynağı bilinmeyen değerler alınmaz.
- Üç saat içindeki iki komşusundan da aynı yönde en az 7 °C sapan tek ölçüm atılır. Örnek: 7 Aralık 2026 saat 09.00'da 17130'un 19,1 °C kaydı.
- Günlük uç değerler saatlik kayıtlardan hesaplanır; cihazın kesintisiz ölçtüğü uçlardan az farklı olabilir.
- Kabul edilmiş günlük kayıt korunur.

## Kesintiye karşı koruma

- Canlı veri işi, bugünün tahmini yoksa günlük akışı, site geride kaldıysa yayını başlatır.
- Veri kesilirse [health.py](verification/health.py) GitHub'da tek bir kayıt açar, düzelince kapatır.
- Bugünün raporu yoksa site, etiketli geçici bir Open-Meteo tahmini gösterir. Bu değer arşive ve puana girmez.
- GitHub zamanlaması gecikebilir. Kesin saat için [dış zamanlayıcı](ops/README.md) kullanılır.

## Sınırlar

Saatlik ölçümler, model çözünürlüğü ve istasyon çevresi hata kaynağıdır. Geçmiş başarı gelecekteki başarıyı garanti etmez. MGM verileri [kullanım şartları](https://mgm.gov.tr/site/yasal-uyari.aspx) nedeniyle yeniden yayımlanmaz.
