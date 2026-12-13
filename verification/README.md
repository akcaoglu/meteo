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
