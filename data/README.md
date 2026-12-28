# Veri sözleşmesi

Zamanlar ISO 8601, günler Europe/Istanbul (00.00–24.00). Sıcaklık °C, yağış mm, kar cm, rüzgâr km/sa. Eksik değer `null`; sıfır yalnız ölçülmüş veya tahmin edilmiş sıfırdır.

| Klasör | İçerik |
|---|---|
| `forecasts/` | Çankaya'nın özgün günlük tahmini, değiştirilmez |
| `station_forecasts/<istasyon>/` | 17130 ve LTAC'nin özgün günlük tahmini |
| `learning/reference_forecasts/` | 28 Aralık 2026 öncesi istasyon tahminleri |
| `revisions/` | Aynı gün yapılan güncelleme; puanlanmaz |
| `reference/models/<gün>/` | Modellerin yayın günündeki kayıtları |
| `reference/ensembles/<gün>/` | Topluluk üyelerinin günlük değerleri |
| `reference/observations/<istasyon>/` | Günlük ölçülen uç değerler ve kalite |
| `reference/synop/reports/<istasyon>/` | Çözülmüş üç saatlik istasyon raporları, UTC gününe göre |
| `reference/synop/days/<istasyon>/` | Geçici günlük sıcaklık ve 21.00–21.00 yağış toplamı |
| `candidates/<gün>/` | Denenen kaynakların tahminleri; kullanılmaz |
| `candidates/report.json` | Denenen kaynakların karşılaştırması |
| `network/hourly/<istasyon>/` | Saatlik ölçümler; her değerin kaynağı yazılıdır |
| `network/daily_reports/` | GHCN-Daily raporları; puanlanmaz |
| `backtest/<istasyon>.csv` | Geçmiş model tahminleri ve ölçümler. Sütun: `model\|gün önce\|alan` |
| `learning/state.json` | Düzeltmenin sınama sonuçları |
| `live/` | Son METAR ölçümü |

## Tahmin kaydı

`schema: 1`, `id`, `issued_date`, `issued_at`, `target`, `method`, `status`, `summary`, `limitations`, `report`, `sources`, `today` ve tam yedi öğeli `days`. Gün alanları:

- `tmin`, `tmax`, `tmin_range`, `tmax_range`; `range_kind`: `error80` (sınama hatalarının %80 aralığı) veya `models` (modellerin uçları)
- `rain_mm`, `rain_event` (≥ 1 mm), `rain_probability`, `snow_cm`, `precipitation_type`
- `frost_event` (en düşük < 0 °C), `frost_probability`
- `wind_max_kmh`, `gust_kmh`, `wind_direction`, `cloud`
- `adaptive`: düzeltme uygulandı mı; `weights`: modellerin sapması ve ağırlığı; `local_baseline`: eski yöntemin değeri

## Ölçüm kalitesi

`temp_qc` için en az 20 saat dilimi ve en çok 3 saat boşluk gerekir. `available_at` ilk erişim zamanıdır, geriye alınmaz.
