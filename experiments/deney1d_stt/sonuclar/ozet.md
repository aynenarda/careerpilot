# Deney 1d: Whisper model boyutları — sonuçlar

400 kayıt (Deney 1b/1c ile aynı), int8, CPU (2 çekirdek). Konuşma süresi her modelde aynı Silero VAD'den.

| Model | Parametre | Kelime hata oranı (%95 GA) | Hatasız kayıt | Kayıt başına süre | Gerçek zaman oranı | Akıcılık ρ (%95 GA) | Telaffuz ρ (%95 GA) |
|---|---|---|---|---|---|---|---|
| tiny.en | 39 M | %32.5 (%25.5–%40.1) | %34.8 | 364 ms | 0.09 | 0.63 (0.48–0.75) | 0.70 (0.62–0.76) |
| base.en | 74 M | %24.3 (%18.6–%30.5) | %45.2 | 720 ms | 0.19 | 0.67 (0.53–0.78) | 0.69 (0.60–0.76) |
| small.en | 244 M | %20.2 (%15.4–%26.0) | %47.5 | 2163 ms | 0.58 | 0.69 (0.54–0.79) | 0.66 (0.56–0.74) |
| medium.en | 769 M | %18.7 (%13.9–%24.3) | %52.2 | 5190 ms | 1.41 | 0.69 (0.55–0.78) | 0.68 (0.58–0.75) |

## small.en modeline göre farklar (eşleştirilmiş, konuşmacı bazlı bootstrap)

| Model | Kelime hata oranı farkı | Akıcılık ρ farkı | Telaffuz ρ farkı |
|---|---|---|---|
| tiny.en | +12.2 puan (+8.8 – +16.0) | -0.052 (-0.087 – -0.019) | +0.039 (-0.007 – +0.090) |
| base.en | +4.1 puan (+1.7 – +6.8) | -0.012 (-0.038 – +0.013) | +0.028 (-0.011 – +0.070) |
| medium.en | -1.5 puan (-3.6 – +0.3) | +0.001 (-0.028 – +0.024) | +0.013 (-0.016 – +0.042) |

Gerçek zaman oranı: işlem süresi ÷ ses süresi; 1'in altı, kayıt süresinden daha hızlı işleniyor demek.
