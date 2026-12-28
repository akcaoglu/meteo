# Tahmin doğrulama

İki ayrı sonuç tutulur ve birbirine karıştırılmaz:

- **Sıralı sınama:** düzeltme yönteminin son bir yıldaki hatası. Geçmiş model tahminleriyle hesaplanır. Çıktı: `data/learning/state.json`.
- **Canlı karne:** gerçekten yayımlanmış tahminlerin hatası. Sitede "Yayımlanan tahminlerin karnesi" altında gösterilir. 28 Aralık 2026 öncesi eski yöntemdir.

Her ikisinde de ortalama mutlak hata ve sapma (tahmin eksi ölçüm) verilir. Karşılaştırma ölçütleri, eski üç model ortancası ve bilinen son günün değerinin sürmesidir.

| Dosya | Görev |
|---|---|
| `reference_collect.py` | Model, topluluk ve METAR kayıtları |
| `network_collect.py` | İstasyon ağı: GHCNh, Meteostat, METAR |
| `synop_collect.py` | Üç saatlik istasyon raporları, yağış |
| `candidates.py` | Denenen kaynakların kaydı ve karşılaştırması |
| `quality.py` | Tek ölçümlük sıçramaları eler |
| `calibration.py` | Düzeltme ve sıralı sınama |
| `contest.py` | Aylık yöntem yarışması |
| `auto_forecast.py` | Üç noktanın tahmini ve günlük rapor |
| `build.py`, `reference_score.py` | Skorlar ve site verisi |
| `backfill.py` | Geçmiş sınama seti, ayda bir yenilenir |
| `live_collect.py` | Son METAR ölçümü |
| `health.py` | Kesinti bildirimi |

Testler: `python3 -m unittest discover -s verification -p 'test_*.py'`. Test değerleri yapaydır, performans göstermez.
