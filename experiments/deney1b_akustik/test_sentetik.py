"""Sentetik "konuşma" ile birim testi: hece ve duraklama sayısı önceden bilinir.

Her hece: 120-160 Hz perdeli, harmonik zengin, yükselip alçalan bir ses
patlaması. Heceler arasında kısa (40-80 ms) geçişler, gruplar arasında
uzun sessizlik (duraklama) var. Arka planda hafif gürültü.

Çalıştırma: python test_sentetik.py
"""

import numpy as np

from akustik_olcutler import Ayarlar, olc

SR = 16000
rng = np.random.default_rng(0)


def hece(sure, f0, sr=SR):
    t = np.arange(int(sure * sr)) / sr
    f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 3 * t))          # hafif perde oynaması
    faz = 2 * np.pi * np.cumsum(f) / sr
    s = sum(np.sin(k * faz) / k for k in range(1, 15))        # harmonikler
    zarf = np.sin(np.pi * t / sure) ** 1.5
    return s * zarf


def sessizlik(sure, sr=SR):
    return np.zeros(int(sure * sr))


def cumle(gruplar, ara=0.06, duraklama=0.5):
    """gruplar: her grup içindeki hece sayısı. Gruplar arası = duraklama."""
    parcalar = [sessizlik(0.4)]
    for gi, n in enumerate(gruplar):
        for i in range(n):
            parcalar.append(hece(rng.uniform(0.14, 0.22), rng.uniform(120, 160))
                            * rng.uniform(0.5, 1.0))
            if i < n - 1:
                parcalar.append(sessizlik(rng.uniform(0.02, ara)))
        if gi < len(gruplar) - 1:
            parcalar.append(sessizlik(duraklama))
    parcalar.append(sessizlik(0.4))
    x = np.concatenate(parcalar)
    return 0.3 * x / np.abs(x).max() + rng.normal(0, 0.002, len(x))


def gurultu_patlamasi(x, t, sure=0.1):
    """Sesli olmayan (perdesiz) gürültü: hece sayılmamalı."""
    i = int(t * SR)
    x = x.copy()
    x[i:i + int(sure * SR)] += rng.normal(0, 0.15, int(sure * SR))
    return x


durumlar = [
    ("akıcı, duraklama yok", [9], 0),
    ("iki duraklama", [4, 3, 5], 2),
    ("çok duraklama", [2, 1, 2, 1, 2], 4),
    ("kısa duraklama (0,2 sn) sayılmamalı", [4, 4], 0),
]

hata = 0
for ad, gruplar, beklenen_dur in durumlar:
    d = 0.2 if "kısa" in ad else 0.5
    x = cumle(gruplar, duraklama=d)
    s = olc(x, SR, Ayarlar())
    beklenen_hece = sum(gruplar)
    ok = s.hece_sayisi == beklenen_hece and s.duraklama_sayisi == beklenen_dur
    hata += not ok
    print(f"{'OK ' if ok else 'HATA'} {ad:38s} hece {s.hece_sayisi:2d}/{beklenen_hece:2d}  "
          f"duraklama {s.duraklama_sayisi}/{beklenen_dur}  süre {s.konusma_suresi:.2f} sn")

# Perdesiz gürültü patlaması hece sayılmamalı
x = gurultu_patlamasi(cumle([3, 3]), 0.4 + 0.6 * 3 + 0.2)
s = olc(x, SR)
ok = s.hece_sayisi == 6
hata += not ok
print(f"{'OK ' if ok else 'HATA'} {'gürültü patlaması hece sayılmamalı':38s} hece {s.hece_sayisi}/6")

# 44,1 kHz stereo giriş de aynı sonucu vermeli
from scipy.signal import resample_poly
x16 = cumle([5, 4])
x44 = np.stack([resample_poly(x16, 441, 160)] * 2, axis=1)
a, b = olc(x16, 16000), olc(x44, 44100)
ok = a.hece_sayisi == b.hece_sayisi == 9 and a.duraklama_sayisi == b.duraklama_sayisi == 1
hata += not ok
print(f"{'OK ' if ok else 'HATA'} {'44,1 kHz stereo giriş':38s} hece {b.hece_sayisi}/9")

print("\nTüm testler geçti." if hata == 0 else f"\n{hata} test başarısız.")
raise SystemExit(hata)
