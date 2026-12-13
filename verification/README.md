# Tahmin doğrulama

Amaç, yerel tahminlerin başarısını ölçmek ve yöntem değişikliklerini gözleme dayandırmaktır. Henüz doğrulanmış performans serisi bulunmamaktadır.

Tahminin üretim zamanı, hedef istasyon veya alan, geçerlilik günü, tahmin ufku, tahmin edilen değer, gerçekleşen ölçüm, birim, veri kaynağı ve kalite bilgisi eşleştirilir. Yağış olayının eşiği ve ölçüm dönemi önceden tanımlanır. Kent geneli tahmini tek bir istasyonla karşılaştırılırken temsil farklılığı açıklanır.

- Sıcaklık: minimum ve maksimum sıcaklık için ayrı MAE (ortalama mutlak hata) ve bias (ortalama işaretli hata: tahmin eksi gözlem).
- Yağış: tanımlı ikili olay için, gerçek olasılık tahmini mevcutsa Brier skoru; olasılık yoksa olay gerçekleşmesi ayrı değerlendirilir.
- Ufuk: 1, 3, 5 ve 7 gün önceden yapılan tahminler ayrı gruplandırılır; örnek sayısı ve eksik veriler açıklanır.
- Referans: yeterli veri varsa ham model ve basit süreklilik tahmini gibi referanslarla karşılaştırma yapılır.
- Kalibrasyon: yalnızca geçmiş veriye dayanır; bağımsız ve zaman sıralı doğrulama ile sınanır. Küçük örneklemde başarı iddiasında bulunulmaz.

Kamuya paylaşılması uygun türetilmiş doğrulama kayıtları yeterli veri biriktikçe bu dizinde makine okunabilir biçimde yayımlanabilir. Üçüncü taraf ham veri dağıtım şartları ve kişisel veri sınırları gözetilir.

Amatör gözlem istasyonları kamuya açık doğrulama kayıtlarında sabit anonim kodlarla temsil edilir; kimlik eşleştirmeleri ve doğrudan istasyon bağlantıları yayımlanmaz.

## Uygulama

[Veri sözleşmesi](../data/README.md) ve [hesaplama motoru](build.py) kanonik alanları ve eşleştirme kurallarını belirler. `python3 -m unittest discover -s verification -p 'test_*.py'` testleri; `python3 verification/build.py` site verisini üretir. MAE, RMSE, bias, Brier ve eşleşmiş referans beceri skorları, POD/FAR/CSI, aralık kapsaması, örnek sayısı ve eksik veri bilgisi sunulur. Aylık ve 30/90 günlük özetler üretilir. 13 Aralık deneme yayını skor dışıdır. Kalibrasyon yalnız aday raporudur; insan/meteorolojik değerlendirme ve sürümlü kabul olmadan tahmin üretimine uygulanmaz.
