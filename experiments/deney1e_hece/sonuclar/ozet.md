# Deney 1e: Hece dedektörünü iyileştirme — sonuçlar

Ayar: speechocean762 train, 500 yetişkin kaydı (67 konuşmacı). Test: Deney 1b/1c/1d ile aynı 400 kayıt (61 konuşmacı, eğitimle ortak konuşmacı yok).

## Seçilen ayarlar

| Ayar | Sessizlik eşiği (dB) | Çukur (dB) | Pencere (ms) | Seslilik eşiği | Eğitim: ρ gerçek hece hızı | Eğitim: ρ akıcılık |
|---|---|---|---|---|---|---|
| Varsayılan (Deney 1b) | -25 | 2.0 | 64 | 0.45 | 0.78 | 0.61 |
| Hece hedefli ayar | -15 | 3.0 | 24 | 0.25 | 0.82 | 0.74 |
| Akıcılık hedefli ayar | -15 | 2.0 | 24 | 0.25 | 0.80 | 0.74 |

## Test kümesi: uzman akıcılık puanıyla uyum

| Ölçüt | Hız ρ | %95 GA | Birleşik ρ (hız − duraklama) | %95 GA | Hece sayım hatası | ρ gerçek hece hızı |
|---|---|---|---|---|---|---|
| Varsayılan (Deney 1b) | 0.51 | 0.35 – 0.65 | 0.54 | 0.37 – 0.67 | %20 | 0.71 |
| Hece hedefli ayar | 0.61 | 0.47 – 0.71 | 0.62 | 0.48 – 0.73 | %36 | 0.66 |
| Akıcılık hedefli ayar | 0.58 | 0.44 – 0.70 | 0.60 | 0.46 – 0.72 | %52 | 0.63 |
| Gerçek hece hızı (CMU, tavan) | 0.74 | 0.61 – 0.82 | 0.72 | 0.60 – 0.81 | %0 | 1.00 |
| Whisper small kelime hızı | 0.69 | 0.54 – 0.79 | 0.68 | 0.54 – 0.78 | — | — |
| Whisper base kelime hızı | 0.67 | 0.53 – 0.78 | 0.66 | 0.53 – 0.77 | — | — |

## Eşleştirilmiş farklar (konuşmacı bazlı bootstrap)

- Hece hedefli − Varsayılan (Deney 1b): +0.097 (%95 GA +0.018 – +0.176)
- Hece hedefli − Whisper small kelime hızı: -0.081 (%95 GA -0.158 – -0.005)
- Hece hedefli − Akıcılık hedefli ayar: +0.022 (%95 GA -0.012 – +0.053)

## Akıcılık bandına göre sayım / gerçek hece oranı (test)

| Bant | n | Varsayılan | Hece hedefli ayar |
|---|---|---|---|
| 3–5 | 46 | 1.44 | 1.69 |
| 6–7 | 99 | 1.23 | 1.43 |
| 8–10 | 255 | 0.95 | 1.23 |
