"""Deney 1e: hece dedektörünü eğitim bölümünde ayarla, test kümesinde ölç.

Izgara araması (yalnızca eğitim kayıtları, test konuşmacılarından ayrı):
  sessizlik eşiği, çukur derinliği, yoğunluk penceresi, seslilik eşiği
İki seçim ölçütü:
  hece hedefli    : dedektörün hece hızı ile CMU sözlüğünden hesaplanan gerçek hece hızı arasındaki ρ
  akıcılık hedefli: dedektörün hece hızı ile uzman akıcılık puanı arasındaki ρ (eğitim puanları)
Test kümesinde varsayılan ayar (Deney 1b), iki ayarlı sürüm, gerçek hece hızı (tavan)
ve Whisper kelime hızı (Deney 1d) aynı 400 kayıtta karşılaştırılır.

Çalıştırma: python hazirla.py && python ayarla.py   (2 çekirdekte ~10 dk)
"""

from __future__ import annotations

import itertools
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent / "deney1b_akustik"))
from akustik_olcutler import HEDEF_SR, Ayarlar, hece_cekirdekleri  # noqa: E402

SONUC = KLASOR / "sonuclar"
IZGARA = {"sessizlik_db": [-15, -20, -25, -30, -35],
          "min_cukur_db": [0.5, 1.0, 1.5, 2.0, 3.0, 4.0],
          "pencere_sn": [0.024, 0.032, 0.048, 0.064],
          "seslilik_esigi": [0.25, 0.35, 0.45, 0.60]}
VARSAYILAN = {"sessizlik_db": -25, "min_cukur_db": 2.0, "pencere_sn": 0.064, "seslilik_esigi": 0.45}
B = 2000
_KAYIT = None


def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = ~(np.isnan(a) | np.isnan(b))
    return float(spearmanr(a[m], b[m]).statistic)


def yukle(ad):
    with open(KLASOR / "onbellek" / f"{ad}.pkl", "rb") as f:
        k = pickle.load(f)
    for r in k:
        s = r["seg"]
        r["span"] = (s[-1][1] - s[0][0]) if s else np.nan
        r["duraklama"] = sum(s[i + 1][0] - s[i][1] >= 0.3 for i in range(len(s) - 1))
    return k


def say(param, kayitlar):
    ay = Ayarlar(**param)
    return np.array([len(hece_cekirdekleri(r["ses"].astype(np.float64), HEDEF_SR, ay, r["seg"])[0])
                     for r in kayitlar], float)


def _isci_baslat(ad):
    global _KAYIT
    _KAYIT = yukle(ad)


def _degerlendir(param):
    h = say(param, _KAYIT)
    span = np.array([r["span"] for r in _KAYIT])
    ref = np.array([r["ref_hece"] for r in _KAYIT], float)
    akc = np.array([r["akicilik"] for r in _KAYIT])
    hiz, ref_hiz = h / span * 60, ref / span * 60
    return {**param, "rho_ref_hiz": rho(hiz, ref_hiz), "rho_akicilik": rho(hiz, akc),
            "mutlak_yuzde_hata": float(np.mean(np.abs(h - ref) / ref)), "ort_oran": float(np.mean(h / ref))}


def main():
    SONUC.mkdir(exist_ok=True)
    adaylar = [dict(zip(IZGARA, v)) for v in itertools.product(*IZGARA.values())]
    print(f"{len(adaylar)} ayar × 500 eğitim kaydı")
    with Pool(2, initializer=_isci_baslat, initargs=("egitim",)) as p:
        izgara = p.map(_degerlendir, adaylar, chunksize=8)
    with open(SONUC / "izgara_egitim.json", "w") as f:
        json.dump(izgara, f, indent=1)

    secim = {"Varsayılan (Deney 1b)": VARSAYILAN,
             "Hece hedefli ayar": max(izgara, key=lambda r: r["rho_ref_hiz"]),
             "Akıcılık hedefli ayar": max(izgara, key=lambda r: r["rho_akicilik"])}
    secim = {k: {a: v[a] for a in IZGARA} for k, v in secim.items()}
    egitim_skor = {k: next(r for r in izgara if all(r[a] == v[a] for a in IZGARA)) for k, v in secim.items()}

    # ------------------------------------------------ test
    te = yukle("test")
    span = np.array([r["span"] for r in te])
    akc = np.array([r["akicilik"] for r in te])
    ref = np.array([r["ref_hece"] for r in te], float)
    dur = np.array([r["duraklama"] for r in te], float)
    kon = np.array([r["konusmaci"] for r in te])
    olcutler = {}
    for ad, prm in secim.items():
        h = say(prm, te)
        olcutler[ad] = {"hiz": h / span * 60, "hata": float(np.mean(np.abs(h - ref) / ref)),
                        "rho_ref": rho(h / span, ref / span)}
    olcutler["Gerçek hece hızı (CMU, tavan)"] = {"hiz": ref / span * 60, "hata": 0.0, "rho_ref": 1.0}
    d1d = KLASOR.parent / "deney1d_stt" / "sonuclar"
    for m, etiket in (("small.en", "Whisper small kelime hızı"), ("base.en", "Whisper base kelime hızı")):
        y = d1d / f"{m}.jsonl"
        if y.exists():
            w = {json.loads(s)["test_index"]: json.loads(s) for s in y.read_text().splitlines() if s.strip()}
            olcutler[etiket] = {"hiz": np.array([w[r["test_index"]]["kelime"] / r["span"] * 60 for r in te]),
                                "hata": None, "rho_ref": None}

    gr = [np.where(kon == k)[0] for k in np.unique(kon)]
    rng = np.random.default_rng(0)
    orn = [np.concatenate([gr[j] for j in rng.integers(0, len(gr), len(gr))]) for _ in range(B)]
    ga = lambda f: np.percentile([f(i) for i in orn], [2.5, 97.5]).tolist()
    z = lambda v: (v - np.nanmean(v)) / np.nanstd(v)

    tablo = []
    for ad, o in olcutler.items():
        hz = o["hiz"]
        bir = z(hz) - z(dur)
        tablo.append({"olcut": ad, "rho": rho(hz, akc), "ga": ga(lambda i: rho(hz[i], akc[i])),
                      "rho_birlesik": rho(bir, akc), "ga_birlesik": ga(lambda i: rho(bir[i], akc[i])),
                      "hece_hatasi": o["hata"], "rho_gercek_hiz": o["rho_ref"]})
    farklar = {}
    taban = olcutler["Hece hedefli ayar"]["hiz"]
    for ad in ("Varsayılan (Deney 1b)", "Whisper small kelime hızı", "Akıcılık hedefli ayar"):
        if ad in olcutler:
            o = olcutler[ad]["hiz"]
            farklar[f"Hece hedefli − {ad}"] = {"fark": rho(taban, akc) - rho(o, akc),
                                              "ga": ga(lambda i: rho(taban[i], akc[i]) - rho(o[i], akc[i]))}

    ozet = {"secilen_ayarlar": secim, "egitim_skorlari": egitim_skor, "test": tablo, "farklar": farklar}
    (SONUC / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2, default=float))

    f2 = lambda v: "—" if v is None else f"{v:.2f}"
    s = ["# Deney 1e: Hece dedektörünü iyileştirme — sonuçlar", "",
         "Ayar: speechocean762 train, 500 yetişkin kaydı (67 konuşmacı). Test: Deney 1b/1c/1d ile aynı 400 kayıt "
         "(61 konuşmacı, eğitimle ortak konuşmacı yok).", "", "## Seçilen ayarlar", "",
         "| Ayar | Sessizlik eşiği (dB) | Çukur (dB) | Pencere (ms) | Seslilik eşiği | Eğitim: ρ gerçek hece hızı | Eğitim: ρ akıcılık |",
         "|---|---|---|---|---|---|---|"]
    for ad, p in secim.items():
        e = egitim_skor[ad]
        s.append(f"| {ad} | {p['sessizlik_db']} | {p['min_cukur_db']} | {p['pencere_sn'] * 1000:.0f} | "
                 f"{p['seslilik_esigi']} | {e['rho_ref_hiz']:.2f} | {e['rho_akicilik']:.2f} |")
    s += ["", "## Test kümesi: uzman akıcılık puanıyla uyum", "",
          "| Ölçüt | Hız ρ | %95 GA | Birleşik ρ (hız − duraklama) | %95 GA | Hece sayım hatası | ρ gerçek hece hızı |",
          "|---|---|---|---|---|---|---|"]
    for r in tablo:
        hata = "—" if r["hece_hatasi"] is None else f"%{r['hece_hatasi'] * 100:.0f}"
        s.append(f"| {r['olcut']} | {f2(r['rho'])} | {f2(r['ga'][0])} – {f2(r['ga'][1])} | {f2(r['rho_birlesik'])} | "
                 f"{f2(r['ga_birlesik'][0])} – {f2(r['ga_birlesik'][1])} | {hata} | {f2(r['rho_gercek_hiz'])} |")
    s += ["", "## Eşleştirilmiş farklar (konuşmacı bazlı bootstrap)", ""]
    for ad, f in farklar.items():
        s.append(f"- {ad}: {f['fark']:+.3f} (%95 GA {f['ga'][0]:+.3f} – {f['ga'][1]:+.3f})")
    (SONUC / "ozet.md").write_text("\n".join(s) + "\n")
    print("\n".join(s))


if __name__ == "__main__":
    main()
