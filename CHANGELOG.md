# Yöntem ve yayın değişiklikleri

## 2026-12-28 — 2.3 istasyon raporları ve yağış karnesi

- 17130 ve Esenboğa'nın üç saatlik raporları NOAA'dan alınıyor, Esenboğa'da DWD yedek. Ankara Bölge'nin karnesi beş gün yerine ertesi gün güncellenebilir.
- Yağış ilk kez ölçülüyor; yağış olasılığı puanlanıyor.
- Dört yeni kaynak tahmine karışmadan deneniyor.
- Dokuz ek model sınandı, hiçbiri eklenmedi. Tahmin yöntemi değişmedi.

## 2026-12-28 — 2.2 aylık yöntem yarışması

- Her ay 16 sıcaklık ayarı ve üç don olasılığı hesabı geçmiş veride yarışır; yalnız anlamlı ve şansla açıklanamayan kazanç yöntemi değiştirir.
- İlk yarışma: 17130'da yeni ayar son 180 günde ortalama hatayı %2,4, LTAC'de %3,2 azalttı.
- Don olasılığı: 17130'da iki hesabın ortalaması (Brier %6 daha iyi, sınırda), LTAC'de geçmiş hatalar (%18 daha iyi) seçildi. Karşılaştırma topluluk arşivi olmadığı için altı modelin payıyla yapıldı.
- İlk denemede model payı, canlı sistemdeki sıcaklık düzeltmesini içermiyordu; bu haliyle don hesapları sınavı geçememişti. Karşılaştırma canlı sisteme benzetilince geçtiler.
- Yeni yöntem 29 Aralık 2026 tahminiyle devreye girer.

## 2026-12-28 — 2.1 yeni site tasarımı

- Tek uzun sayfa üçe bölündü: Tahmin, Doğruluk, Arşiv. Eski bağlantılar yeni sayfalara yönlenir.
- Bütün günler ortak bir sıcaklık ölçeğinde, don sınırıyla birlikte gösterilir; ayrıntılar gün satırında açılır.
- WCAG 2.2 AA kuralları otomatik denetlenir: üç sayfa, dört genişlik, açık ve koyu tema.
- Tahmin yöntemi değişmedi.

## 2026-12-28 — 2.0 ölçümle sınanan tahmin

- Çankaya'ya en yakın resmi istasyon olan Ankara Bölge (17130) için NOAA GHCNh ölçümleri alınıyor; tahminler ilk kez kent merkezinde puanlanabiliyor.
- Düzeltme yöntemi yenilendi: altı model, model başına sapma, mevsim penceresi. Son bir yılın sıralı sınamasında 17130'da bir gün sonrası hatası en düşük sıcaklıkta 0,95'ten 0,70 °C'ye, en yüksekte 0,88'den 0,66 °C'ye indi.
- Yağış ve don olasılığı, rüzgâr, hamle, bulut, kar ve bugünün özeti eklendi. Etiketler ile olay alanları aynı kuralı kullanıyor.
- Yayın zinciri onarıldı: yedekten üretilen tahmin artık siteyi de yeniliyor, denetim yayımlanan sayfaya bakıyor.
- Meteostat'ın yeni sütun düzeni ve GHCN-Daily kayıt hatası düzeltildi; kapanan NOAA ISD yerine GHCNh kullanılıyor. Tek ölçümlük sıçramalar eleniyor.
- Veri kesintisi artık GitHub'da kayıt açıyor.
- Kullanılmayan yerel istasyon (APRS) bağlantısı kaldırıldı.
- Lisans eklendi: kod MIT, veri CC BY 4.0.

## 2026-12-14 — 1.2 otomatik öğrenme

- Günlük otomatik tahmin, istasyon ağı taraması ve ilk uyarlamalı ağırlık denemesi. Hiçbir düzeltme devreye girmedi.

## 0.9 — Otomatik yayın ve veri laboratuvarı

- Günlük tahmin üretimi, yeniden deneme ve Pages dağıtımı GitHub Actions üzerinde çalışır.
- Mobil öncelikli yeni site, canlı görünüm, tahmin grafiği, filtreli ölçüm/tahmin analizi, aylık hata, model ayrışması, yerel katkı ve CSV dışa aktarımı.

## 2026-12-13 — 0.8 güncel görünüm

- İlk raporun akşam güncellemesi üç modelin gerçek kayıtlarından üretildi; özgün tahmin ve skor dışı statüsü korundu.
- Güncel model koşulları ziyaret sırasında doğrudan Open-Meteo üzerinden alınır; ölçüm olarak sunulmaz.

## 2026-12-13 — 0.7 açık veri ağı

- GitHub Actions üzerinden günlük METAR arşivi ve üç bağımsız model ailesi için ayrı anlık kayıtlar; kaynak erişim durumu ve ölçüm kalitesi kaydı.
- Havalimanı konumuna özgü model doğrulaması, ortak örneklem karşılaştırması ve siteye ayrı sonuç bölümü. İlk gerçek erişim ve ölçüm birikimi otomatik çalışmada sınanır.

## 2026-12-13 — 0.6 yerel gözlem

- Alternatif APRS paket erişimi doğrulandı; zaman damgası uyuşmazlıkları tespit edildi.
- Paket çözümleme ve kalite kontrolleri, zorunlu gözlem katkısı kaydı ve aynı örneklemde model karşılaştırması eklendi.
- İlk rapora sonradan yapılan gözlem incelemesi eklendi; özgün tahmin korunuyor. Sürekli veri alımı ve gerçek gözlemle kalibrasyon henüz doğrulanmadı.

## 2026-12-13 — 0.5 site

- Açık/koyu/sistem teması, okunabilir renkler, dokunmatik ve klavye kullanımı, etiketli grafikler ve mobil gün ayrıntıları.
- Projenin deneysel ve amatör niteliği açıkça belirtiliyor. Tahminler ve hesaplama yöntemi değişmedi.

## 2026-12-13 — 0.4 site

- Mobil uyumlu yeni görünüm; gün seçimi, sıcaklık kartları ve sadeleştirilmiş başarı paneli.
- Ana sayfa ve arşiv sadeleştirildi. Teknik açıklamalar ilgili alt bölümlerde korunuyor.
- Tahmin kayıtları, ölçüm ve hesaplama yöntemleri değişmedi.

## 2026-12-13 — 0.3 altyapı

- Önceden yayımlanan deneme raporu standart veri biçimine aktarıldı; günlük zaman tanımı uyumsuzluğu nedeniyle puanlanmaz.
- Sabit anonim doğrulama hedefi, kalite kontrolü, deterministik Python hesapları ve mobil site tasarımı eklendi. Yeterli gözlem yok; kalibrasyon üretime alınmadı.
- Günlük, 30/90 günlük ve aylık metrikler, aynı örneklemde referans karşılaştırması ve ileri-zaman sapma düzeltme adayı analizi eklendi.
