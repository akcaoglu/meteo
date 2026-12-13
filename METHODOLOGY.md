# Tahmin metodolojisi

Sürüm 0.2 — 13 Aralık 2026. Başlangıç yöntem çerçevesidir; sürekli veri erişimi, uygulama ve tahmin becerisi henüz doğrulanmamıştır. Raporlarda gerçekten kullanılan kaynak ve yöntemler ayrıca belirtilir.

## Kapsam

Ankara ve özellikle yerel istasyon ağının temsil ettiği alanlar için günlük, yedi günlük tahmin. Takvim günleri Europe/Istanbul saat diliminde 00.00–24.00 olarak tanımlanır. Yerel mikroklima farklılıkları kent geneline otomatik olarak genellenmez.

## Gözlemler ve kalite kontrolü

Yerel APRS meteoroloji istasyonlarının güncel, günlük, haftalık, aylık ve yıllık serileri kullanılabildiği ölçüde incelenir. İstasyon konumu, rakımı, ölçüm zamanı, güncellik, sensör koşulları, birimler ve basınç referansı kontrol edilir. Erişilemeyen değerler eksik olarak işaretlenir; yinelenen paketler, sayaç sıfırlamaları, uç değerler ve veri boşlukları değerlendirilir. Basınç değişimleri 1, 3, 6, 12 ve 24 saatlik aralıklarda yeterli veri olduğunda hesaplanır. Sıcaklık, nem, çiy noktası, rüzgar ve yağış birlikte yorumlanır. Tarihsel seriler mevsimsel bağlam ve olası yerel sapmalar için kullanılır; tek yıllık seri iklim normali olarak sunulmaz.

## Gözlem ağının genişletilmesi

Ankara merkezinden yaklaşık 50 km içindeki sabit meteoroloji istasyonları yerel gözlem adayıdır; 50–200 km çevresindeki istasyonlar hava akışı ve cephelerin bölgesel gelişimi için değerlendirilir. Yeni adaylar periyodik olarak araştırılır. Bir istasyonun WX sembolüyle işaretlenmesi, gerçek ve güvenilir dış hava ölçümü yaptığını kanıtlamaz. Son ölçüm zamanı, 24 saatlik ve haftalık süreklilik, sensör koşulları ve bağımsız referanslarla uyum parametre bazında kontrol edilir. Üç saatten eski veri anlık gözlem olarak kullanılmaz; 24 saatten eski veri yalnız tarihsel bağlamda değerlendirilir. Cihaz içi sıcaklık, farklı basınç referansı, hareketli istasyon, yinelenen veya model kökenli yayın ayrıştırılır. Bölgesel gözlemler Ankara'nın yerel sıcaklığına doğrudan ortalanmaz. MGM istasyonları ve erişilebilen havalimanı METAR gözlemleri bağımsız referans olarak değerlendirilir; aynı verinin farklı ağlardan tekrarı bağımsız gözlem değildir. Adayların fiili veri erişimi ve performansı henüz doğrulanmamıştır.

Kamusal raporlarda amatör istasyonlar sabit anonim kodlarla gösterilir; çağrı işaretleri, doğrudan istasyon bağlantıları ve gereksiz kesin konum bilgileri yayımlanmaz. Kaynak ağına genel atıf yapılır.

## Bölgesel modeller ve tahmin

MGM, erişilebilir ECMWF IFS/ENS, GFS/GEFS ve diğer güvenilir model çıktıları ile radar, uydu ve sinoptik analizler karşılaştırılır. Model başlangıç ve tahmin geçerlilik zamanları ayrılır; aynı modelin farklı servislerden sunulması bağımsız kanıt sayılmaz. İlk 24 saatte güncel gözlemler ve kısa vadeli model/radar analizi; 2–3 günde sinoptik ve sayısal modeller; 4–7 günde olasılıksal model dağılımları ve alternatif senaryolar önem kazanır. Sabit, doğrulanmamış model ağırlıkları kullanılmaz. Yerel kalibrasyon ancak yeterli geçmiş gözlem ve bağımsız doğrulama varsa uygulanır.

Yağış türü için yüzey sıcaklığına ek olarak erişilebiliyorsa düşey sıcaklık profili, yaş termometre sıcaklığı, yağış şiddeti ve yüzey koşulları değerlendirilir. Don, buzlanma ve sis olasılığı ayrıca ele alınır. Sayısal yağış olasılıkları doğrulanabilir kaynak veya tanımlı ensemble hesabına dayanır; bunlar yoksa nitel belirsizlik belirtilir.

## Raporlama

Her raporda yayın ve veri zamanları, temel beklenti, son gözlemler, yedi günlük min/max sıcaklık, yağış türü ve olasılığı, mümkünse miktarı, rüzgar, güven düzeyi ve kritik riskler yer alır. İlk 24–48 saat ayrıntılandırılır. Model uyuşmazlığı, kaynak erişim sorunları ve önceki tahmine göre değişimler açıklanır. Resmi MGM uyarıları bağımsız yorumlardan ayrı verilir.

## Doğrulama ve değişiklik yönetimi

[Doğrulama ilkeleri](verification/README.md) uyarınca tahminler eşleşen zaman ve konumdaki gözlemlerle karşılaştırılır. Sonuçları iyileştirdiği gösterilmedikçe yeni kalibrasyon yöntemi üretime alınmaz. Yöntem değişiklikleri tarih ve gerekçeyle kaydedilir. Rapor düzeltmeleri özgün tahminin izini korur.

## Sınırlılıklar

APRS verilerine, model ve gözlem kaynaklarına sürekli erişim garanti değildir. Ölçüm hatası, temsil hatası, model çözünürlüğü ve değişen atmosferik koşullar özellikle uzun tahmin ufkunda belirsizlik doğurur. Bu deneysel çalışma resmi uyarıların yerine geçmez.
