# Deney 1c: Telaffuz ve duraklama eşiği — sonuçlar

400 kayıt, 61 konuşmacı (Deney 1b ile aynı kayıtlar). Uzman doğruluk ve akıcılık puanları arasında ρ = 0.88.

## Cümle düzeyi: uzman telaffuz doğruluğu puanıyla uyum

| Ölçüt | Gerekli bilgi | ρ (doğruluk) | %95 GA | ρ (akıcılık) | Kısmi ρ (akıcılık sabit) |
|---|---|---|---|---|---|
| Ortalama kelime güveni | metin bilinmeden | 0.67 | 0.57 – 0.74 | 0.66 | 0.25 |
| En düşük kelime güveni | metin bilinmeden | 0.60 | 0.51 – 0.67 | 0.60 | 0.21 |
| Güveni < 0,5 kelime oranı | metin bilinmeden | -0.57 | -0.65 – -0.46 | -0.53 | -0.25 |
| Segment ortalama log-olasılığı | metin bilinmeden | 0.59 | 0.47 – 0.68 | 0.55 | 0.27 |
| Okunan kelimelerin ortalama güveni (kayıp kelime = 0) | okunan metinle | 0.64 | 0.54 – 0.72 | 0.64 | 0.23 |
| Kelime doğruluğu (−WER) | okunan metinle | 0.58 | 0.45 – 0.68 | 0.55 | 0.23 |

**Ayırt edici geçerlilik (kısmi Spearman):** ortalama kelime güveni ile doğruluk, akıcılık sabitken 0.25 (%95 GA 0.16 – 0.34); VAD duraklama sayısı ile akıcılık, doğruluk sabitken -0.32 (%95 GA -0.41 – -0.24).

## Kelime düzeyi

2840 hizalanmış kelime, 289 tanesi uzmanca hatalı (puan < 7). Durumlar: {'esit': 2371, 'degisik': 447, 'eksik': 22}.

- Kelime güveni ile uzman kelime puanı: ρ = 0.33 (%95 GA 0.26 – 0.39)
- Hatalı kelimeyi ayırt etme (AUC): 0.81 (%95 GA 0.78 – 0.84)
- Ortalama güven: hatalı kelimelerde 0.58, doğrularda 0.86

| Güven eşiği | Kesinlik | Duyarlılık |
|---|---|---|
| < 0.3 | 0.38 | 0.16 |
| < 0.5 | 0.35 | 0.41 |
| < 0.7 | 0.29 | 0.65 |

## Duraklama eşiği duyarlılığı (uzman akıcılık puanıyla ρ)

| Eşik (sn) | Kaynak | ρ | %95 GA | Duraklamalı kayıt | %≥1 duraklama: 3–5 / 6–7 / 8–10 |
|---|---|---|---|---|---|
| 0.15 | VAD | -0.58 | -0.70 – -0.41 | 106 | 96 / 41 / 8 |
| 0.15 | Whisper | -0.08 | -0.20 – 0.04 | 71 | 37 / 16 / 15 |
| 0.2 | VAD | -0.59 | -0.71 – -0.43 | 94 | 91 / 38 / 5 |
| 0.2 | Whisper | -0.11 | -0.24 – 0.01 | 65 | 37 / 15 / 13 |
| 0.25 | VAD | -0.58 | -0.70 – -0.43 | 89 | 89 / 36 / 5 |
| 0.25 | Whisper | -0.16 | -0.28 – -0.03 | 55 | 35 / 14 / 10 |
| 0.3 | VAD | -0.56 | -0.67 – -0.41 | 80 | 87 / 29 / 4 |
| 0.3 | Whisper | -0.19 | -0.30 – -0.06 | 52 | 35 / 14 / 9 |
| 0.4 | VAD | -0.52 | -0.65 – -0.36 | 65 | 83 / 19 / 3 |
| 0.4 | Whisper | -0.22 | -0.33 – -0.09 | 41 | 35 / 10 / 6 |
| 0.5 | VAD | -0.48 | -0.61 – -0.32 | 48 | 74 / 11 / 1 |
| 0.5 | Whisper | -0.26 | -0.36 – -0.14 | 32 | 35 / 7 / 4 |
| 0.75 | VAD | -0.40 | -0.51 – -0.25 | 26 | 48 / 4 / 0 |
| 0.75 | Whisper | -0.29 | -0.38 – -0.15 | 15 | 28 / 1 / 0 |
| 1.0 | VAD | -0.29 | -0.41 – -0.13 | 14 | 26 / 2 / 0 |
| 1.0 | Whisper | -0.21 | -0.30 – -0.11 | 9 | 15 / 1 / 0 |
