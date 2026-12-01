"""Metne dönüştürme kullanmadan, doğrudan sesten akıcılık ölçütleri.

Hece çekirdeği tespiti, de Jong & Wempe (2009) Praat scriptinin yaklaşımının
numpy/scipy ile yeniden uygulamasıdır:
  1. Yoğunluk (intensity) eğrisi çıkarılır (dB).
  2. Sessizlik eşiği: yoğunluğun %99'luk değeri - 25 dB.
  3. Eşiğin üstündeki yerel tepeler aday hecedir.
  4. Komşu iki tepe arasındaki çukur 2 dB'den sığsa ikisi tek hece sayılır.
  5. Tepe anında ses sesli (voiced, perdesi olan) değilse elenir.

Bu modülde yalnızca sinyal işleme var; veri yükleme ve istatistik
deney_akustik.py dosyasındadır.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.signal import find_peaks, resample_poly

HEDEF_SR = 16000


@dataclass
class Ayarlar:
    sessizlik_db: float = -25.0      # de Jong & Wempe varsayılanı
    min_cukur_db: float = 2.0        # de Jong & Wempe varsayılanı
    min_duraklama_sn: float = 0.3    # Deney 1 ile aynı eşik
    pencere_sn: float = 0.064        # yoğunluk penceresi (Praat, min perde 50 Hz)
    adim_sn: float = 0.010
    perde_min_hz: float = 75.0
    perde_max_hz: float = 600.0
    seslilik_esigi: float = 0.45     # Praat'ın varsayılan voicing threshold'u


@dataclass
class Sonuc:
    hece_sayisi: int
    hece_zamanlari: list = field(default_factory=list)
    konusma_bas: float = float("nan")
    konusma_son: float = float("nan")
    konusma_suresi: float = float("nan")     # ilk ve son konuşma anı arası
    fonasyon_suresi: float = float("nan")    # yalnızca konuşma bölgeleri
    duraklama_sayisi: int = 0
    duraklama_toplam_sn: float = 0.0
    segment_kaynagi: str = ""


def mono_16k(x: np.ndarray, sr: int) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != HEDEF_SR:
        g = np.gcd(int(sr), HEDEF_SR)
        x = resample_poly(x, HEDEF_SR // g, int(sr) // g)
    return x


def _cerceveler(x: np.ndarray, uzunluk: int, adim: int) -> np.ndarray:
    if len(x) < uzunluk:
        x = np.pad(x, (0, uzunluk - len(x)))
    n = 1 + (len(x) - uzunluk) // adim
    return np.lib.stride_tricks.sliding_window_view(x, uzunluk)[::adim][:n]


def yogunluk_db(x: np.ndarray, sr: int, ay: Ayarlar):
    """Kısa süreli enerji, dB. Mutlak seviye önemsiz; eşikler göreli."""
    L = int(round(ay.pencere_sn * sr))
    H = int(round(ay.adim_sn * sr))
    w = np.hanning(L)
    fr = _cerceveler(x, L, H)
    guc = (fr ** 2 * w).sum(axis=1) / w.sum()
    db = 10 * np.log10(guc + 1e-12)
    zaman = (np.arange(len(db)) * H + L / 2) / sr
    return zaman, db


def sesli_mi(x: np.ndarray, sr: int, t: float, ay: Ayarlar) -> bool:
    """t anında normalize öz-ilinti tepe değeri (Boersma 1993 düzeltmesiyle)."""
    L = int(round(3.0 / ay.perde_min_hz * sr))  # en düşük perdenin 3 periyodu
    bas = int(round(t * sr)) - L // 2
    if bas < 0 or bas + L > len(x):
        bas = int(np.clip(bas, 0, max(0, len(x) - L)))
    fr = x[bas:bas + L]
    if len(fr) < L:
        return False
    fr = fr - fr.mean()
    w = np.hanning(L)
    nfft = 1 << int(np.ceil(np.log2(2 * L)))
    rx = np.fft.irfft(np.abs(np.fft.rfft(fr * w, nfft)) ** 2)[:L]
    rw = np.fft.irfft(np.abs(np.fft.rfft(w, nfft)) ** 2)[:L]
    if rx[0] <= 0:
        return False
    r = (rx / rx[0]) / np.maximum(rw / rw[0], 1e-6)
    lo = int(sr / ay.perde_max_hz)
    hi = min(int(sr / ay.perde_min_hz), L // 2)
    return bool(r[lo:hi].max() >= ay.seslilik_esigi)


def hece_cekirdekleri(x, sr, ay: Ayarlar, segmentler=None):
    """Hece çekirdeklerinin zamanlarını (sn) döndürür."""
    zaman, db = yogunluk_db(x, sr, ay)
    esik = max(np.percentile(db, 99) + ay.sessizlik_db, db.min())
    tepeler, _ = find_peaks(db)
    tepeler = tepeler[db[tepeler] > esik]

    # Çukur kuralı: önceki geçerli tepe ile aradaki en düşük nokta
    # mevcut tepeden en az min_cukur_db aşağıda olmalı; değilse aynı hece,
    # yüksek olan tutulur.
    gecerli: list[int] = []
    for p in tepeler:
        if not gecerli:
            gecerli.append(p)
            continue
        q = gecerli[-1]
        cukur = db[q:p + 1].min()
        if db[p] - cukur >= ay.min_cukur_db and db[q] - cukur >= ay.min_cukur_db:
            gecerli.append(p)
        elif db[p] > db[q]:
            gecerli[-1] = p

    sonuc = []
    for p in gecerli:
        t = float(zaman[p])
        if segmentler is not None and not any(a <= t <= b for a, b in segmentler):
            continue
        if sesli_mi(x, sr, t, ay):
            sonuc.append(t)
    return sonuc, esik


def yogunluk_segmentleri(x, sr, ay: Ayarlar):
    """VAD yoksa yedek: eşik üstü bölgeler konuşma sayılır (yapay model yok)."""
    zaman, db = yogunluk_db(x, sr, ay)
    esik = max(np.percentile(db, 99) + ay.sessizlik_db, db.min())
    aktif = db > esik
    segs, bas = [], None
    for t, a in zip(zaman, aktif):
        if a and bas is None:
            bas = t
        elif not a and bas is not None:
            segs.append((bas, t))
            bas = None
    if bas is not None:
        segs.append((bas, float(zaman[-1])))
    # 0,1 sn'den kısa boşlukları birleştir (çerçeve titremesi)
    birlesik = []
    for a, b in segs:
        if birlesik and a - birlesik[-1][1] < 0.1:
            birlesik[-1] = (birlesik[-1][0], b)
        else:
            birlesik.append((a, b))
    return birlesik


def silero_segmentleri(x, sr, min_sessizlik_ms=100, konusma_pad_ms=30, esik=0.5):
    """faster-whisper ile gelen Silero VAD. Deney 1'deki ayarlarla aynı tutun."""
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    secenek = VadOptions(
        threshold=esik,
        min_silence_duration_ms=min_sessizlik_ms,
        speech_pad_ms=konusma_pad_ms,
    )
    ts = get_speech_timestamps(x.astype(np.float32), secenek, sampling_rate=sr)
    return [(d["start"] / sr, d["end"] / sr) for d in ts]


def olc(x, sr, ay: Ayarlar | None = None, segmentler=None, kaynak="") -> Sonuc:
    ay = ay or Ayarlar()
    x = mono_16k(x, sr)
    sr = HEDEF_SR
    if segmentler is None:
        segmentler = yogunluk_segmentleri(x, sr, ay)
        kaynak = kaynak or "yogunluk"
    heceler, _ = hece_cekirdekleri(x, sr, ay, segmentler)
    s = Sonuc(hece_sayisi=len(heceler), hece_zamanlari=heceler, segment_kaynagi=kaynak)
    if segmentler:
        s.konusma_bas = segmentler[0][0]
        s.konusma_son = segmentler[-1][1]
        s.konusma_suresi = s.konusma_son - s.konusma_bas
        s.fonasyon_suresi = sum(b - a for a, b in segmentler)
        boslar = [segmentler[i + 1][0] - segmentler[i][1] for i in range(len(segmentler) - 1)]
        uzun = [g for g in boslar if g >= ay.min_duraklama_sn]
        s.duraklama_sayisi = len(uzun)
        s.duraklama_toplam_sn = float(sum(uzun))
    return s


def ingilizce_hece_tahmini(metin: str) -> int:
    """Referans cümle için kaba hece sayısı (yalnızca doğrulama amaçlı)."""
    import re

    toplam = 0
    for k in re.findall(r"[a-z']+", metin.lower()):
        k = k.replace("'", "")
        if not k:
            continue
        gruplar = re.findall(r"[aeiouy]+", k)
        n = len(gruplar)
        if k.endswith("e") and not k.endswith(("le", "ee", "ye")) and n > 1:
            n -= 1
        if k.endswith(("ed",)) and not k.endswith(("ted", "ded")) and n > 1:
            n -= 1
        toplam += max(1, n)
    return toplam
