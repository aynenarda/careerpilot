# Deney 1b: Akustik akıcılık ölçümü — sonuçlar

400 kayıt, 61 konuşmacı · işleme 670 sn (1674 ms/kayıt) · VAD: silero

| Ölçüt | Spearman ρ | Konuşmacı bazlı %95 GA | n |
|---|---|---|---|
| Hece hızı (akustik) | 0.51 | 0.35 – 0.65 | 400 |
| Artikülasyon hızı (akustik, duraklamasız) | 0.42 | 0.27 – 0.55 | 400 |
| Duraklama sayısı (Silero VAD) | -0.56 | -0.67 – -0.41 | 400 |
| Duraklama sayısı (yoğunluk eşiği, modelsiz) | -0.55 | -0.68 – -0.39 | 400 |
| Toplam duraklama süresi | -0.56 | -0.68 – -0.41 | 400 |
| Ortalama akış uzunluğu (hece/akış) | 0.09 | -0.11 – 0.28 | 400 |
| Fonasyon oranı | 0.54 | 0.37 – 0.68 | 400 |
| Birleşik: z(hece hızı) − z(duraklama) | 0.54 | 0.37 – 0.67 | 400 |
| Referans: doğru metinden kelime hızı | 0.72 | 0.59 – 0.81 | 400 |
| Metin: Whisper kelime hızı | 0.69 | 0.54 – 0.79 | 400 |
| Metin: Whisper zaman damgasından duraklama | -0.18 | -0.30 – -0.05 | 400 |
| Metin: dolgu kelime oranı | -0.01 | -0.03 – 0.02 | 400 |
| Metin: z(Whisper hızı) − z(duraklama) | 0.68 | 0.54 – 0.78 | 400 |

**Akustik hece hızı ile Whisper kelime hızı (aynı kayıtlar):** |ρ| farkı -0.177 (%95 GA -0.275 – -0.082); iki hız ölçümü arasındaki ρ = 0.66

**Metin tarafı:** ortalama kelime hata oranı %20.3; dolgu kelime içeren kayıt 1; en az bir duraklama: Whisper 51, VAD 80 kayıt

**Hece dedektörü doğrulaması:** referans cümle hecesiyle ρ = 0.72, medyan oran 1.00, ortalama mutlak hata %21

| Akıcılık bandı | n | Medyan hece hızı (hece/dk) | En az bir duraklama (%) |
|---|---|---|---|
| 3–5 | 46 | 121 | 87 |
| 6–7 | 99 | 180 | 29 |
| 8–10 | 255 | 213 | 4 |
