# Deney 2: Beceri açığı tespiti — sonuçlar

Test kümesi: 16 CV, 376 rol gereksinimi kararı (%65'i gerçekten eksik). Geliştirme kümesi: 4 CV (yalnızca eşik seçimi).
Var olan becerilerin ifade türü (test): {'acik': 32, 'esanlam': 59, 'dolayli': 42, 'yok': 243}.

## Eksik beceri tespiti

Eksik F1: pozitif sınıf = eksik (başvurudaki Hedef 2 ölçütü). Makro F1: eksik ve var sınıflarının F1 ortalaması.
Güven aralıkları CV bazlı bootstrap ile.

| Yöntem | Eksik F1 | %95 GA | Makro F1 | %95 GA | Var olanı bulma (toplam) | açık / eş anlamlı / dolaylı | Eksiğe 'var' deme |
|---|---|---|---|---|---|---|---|
| K0 Kıyas: her şey eksik | 0.79 | 0.74 – 0.82 | **0.39** | 0.37 – 0.41 | %0 | %0 / %0 / %0 | %0 |
| K1 Anahtar kelime | 0.82 | 0.78 – 0.85 | **0.56** | 0.50 – 0.63 | %18 | %75 / %0 / %0 | %0 |
| K2 Anahtar kelime + alternatif adlar | 0.83 | 0.79 – 0.86 | **0.61** | 0.54 – 0.67 | %24 | %100 / %0 / %0 | %0 |
| A MiniLM | 0.81 | 0.77 – 0.86 | **0.68** | 0.63 – 0.72 | %44 | %78 / %36 / %29 | %10 |
| H MiniLM + K2 | 0.82 | 0.78 – 0.87 | **0.70** | 0.65 – 0.75 | %49 | %100 / %36 / %29 | %10 |
| A BGE | 0.81 | 0.76 – 0.85 | **0.68** | 0.63 – 0.72 | %45 | %75 / %42 / %26 | %12 |
| H BGE + K2 | 0.82 | 0.78 – 0.86 | **0.71** | 0.66 – 0.75 | %51 | %100 / %42 / %26 | %12 |
| A Çok dilli MiniLM | 0.80 | 0.75 – 0.84 | **0.59** | 0.54 – 0.64 | %27 | %75 / %12 / %12 | %7 |
| H Çok dilli MiniLM + K2 | 0.81 | 0.77 – 0.85 | **0.63** | 0.57 – 0.69 | %33 | %100 / %12 / %12 | %7 |

## Rol bazında eksik F1 (test)

| Yöntem | Yazılım geliştirici | Web geliştirici | Veri analisti | Sistem yöneticisi |
|---|---|---|---|---|
| K0 Kıyas: her şey eksik | 0.76 | 0.73 | 0.80 | 0.84 |
| K1 Anahtar kelime | 0.79 | 0.75 | 0.83 | 0.87 |
| K2 Anahtar kelime + alternatif adlar | 0.81 | 0.76 | 0.84 | 0.88 |
| A MiniLM | 0.77 | 0.80 | 0.83 | 0.84 |
| H MiniLM + K2 | 0.79 | 0.81 | 0.84 | 0.85 |
| A BGE | 0.80 | 0.80 | 0.79 | 0.85 |
| H BGE + K2 | 0.81 | 0.81 | 0.80 | 0.86 |
| A Çok dilli MiniLM | 0.75 | 0.79 | 0.81 | 0.85 |
| H Çok dilli MiniLM + K2 | 0.77 | 0.79 | 0.82 | 0.86 |

## Anlamsal yöntemler: eşik ve belirsiz bant

| Model | Eşik (geliştirmede makro F1'e göre) | Belirsiz bant (eşik ±0,05) payı | Bant içi doğruluk | Bant dışı F1 |
|---|---|---|---|---|
| MiniLM | 0.51 | %17 | %63 | 0.84 |
| BGE | 0.7 | %44 | %62 | 0.89 |
| Çok dilli MiniLM | 0.62 | %14 | %61 | 0.82 |
