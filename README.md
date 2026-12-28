# METEO

Ankara için **deneysel, amatör bir meteoroloji projesi**: her gün yedi günlük tahmin, her tahmin için gerçek ölçümle sınama.

**[Web sitesini aç →](https://akcaoglu.github.io/meteo/)**

[Son rapor](reports/2026/12/2026-12-28-update.md) · [Rapor arşivi](reports/README.md) · [Tahmin başarısı](https://akcaoglu.github.io/meteo/dogruluk.html)

| Nokta | Tahmin | Ölçümle sınama |
|---|---|---|
| Çankaya | Altı modelin ortancası | Yok: kamuya açık ölçüm bulunmuyor |
| Ankara Bölge (WMO 17130, yaklaşık 6 km) | İstasyona göre düzeltilmiş | Var, yaklaşık beş gün gecikmeli |
| Esenboğa (LTAC, yaklaşık 28 km) | İstasyona göre düzeltilmiş | Var, günlük |

[Yöntem](METHODOLOGY.md) · [Kaynaklar](SOURCES.md) · [Doğrulama](verification/README.md) · [Açık veri](data/README.md) · [Zamanlayıcı](ops/README.md) · [Değişiklikler](CHANGELOG.md)

Hedef yayın saati 06.30 (Türkiye). Sistem GitHub Actions üzerinde çalışır; kişisel sunucu veya yapay zekâ servisi gerekmez.

METEO resmi meteoroloji hizmeti değildir. Önemli kararlarda ve tehlikeli hava koşullarında [Meteoroloji Genel Müdürlüğünün](https://www.mgm.gov.tr/) tahmin ve uyarılarını esas alın.

## Lisans

Kod: [MIT](LICENSE). Tahminler, raporlar ve veri derlemeleri: [CC BY 4.0](data/LICENSE.md). Üçüncü taraf verileri [kendi koşullarına](SOURCES.md) tabidir.
