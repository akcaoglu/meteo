# METEO arayüzü

**Tek işi:** Ankara'da önümüzdeki günlerin nasıl geçeceğini ve bu tahmine ne kadar güvenileceğini birkaç saniyede göstermek.

## Sayfalar

- `index.html`: bugün, son ölçüm, hafta. Haftanın bütün günleri aynı sıcaklık ölçeğindedir; kesikli çizgi 0 °C'dir. Ayrıntı, günün satırına basınca açılır.
- `dogruluk.html`: önce tek cümlelik sonuç, sonra grafikler, en son açılır teknik ayrıntılar.
- `arsiv.html`: geçmiş raporlar. `?rapor=YYYY-AA-GG` eski bir tahmini açar.

## Kurallar

- Renk tek başına anlam taşımaz: değer, yazı veya çizgi biçimi hep yanındadır.
- Belirsizlik gizlenmez: ince çizgi beklenen aralıktır. Çankaya'da bunun yalnız modellerin uçları olduğu yazılır.
- Ölçüm ile tahmin ayrı yerde ve ayrı adla gösterilir.
- Her grafiğin tablosu vardır.
- Dokunma hedefleri en az 44 piksel yüksekliktedir (cümle içi bağlantılar hariç).

## Renk ve yazı

Mor-kızıl Ankara taşından, sarı bozkırdan, mavi ayazdan gelir. Mavi yalnız 0 °C altı, don ve yağış için; sarı 0 °C üstü ve güneş için kullanılır. Yazı tipi Archivo'dur (SIL OFL), siteden sunulur; dış yazı tipi sunucusu kullanılmaz.

## Denetim

`verification/browser.cjs` üç sayfayı dört genişlikte ve iki temada açar: taşma, hedef boyu, klavye, WCAG 2.2 AA (axe). Otomatik denetim bütün erişilebilirlik sorunlarını bulmaz.
