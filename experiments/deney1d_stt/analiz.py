"""Deney 1d analizi: Whisper boyutlarının doğruluk, hız ve ölçüm uyumu.

Girdi: sonuclar/<model>.jsonl (calistir.py). Saniyeler sürer.
Çıktı: sonuclar/ozet.md, ozet.json, modeller.png
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

KLASOR = Path(__file__).resolve().parent
SONUC = KLASOR / "sonuclar"
MODELLER = {"tiny.en": 39, "base.en": 74, "small.en": 244, "medium.en": 769}  # parametre (milyon)
REFERANS = "small.en"  # Deney 1b ve 1c'de kullanılan model
B = 2000


def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = ~(np.isnan(a) | np.isnan(b))
    return spearmanr(a[m], b[m]).statistic


def yukle():
    tum = {}
    for m in MODELLER:
        y = SONUC / f"{m}.jsonl"
        if not y.exists():
            continue
        d = pd.DataFrame([json.loads(s) for s in y.read_text().splitlines() if s.strip()])
        d["kelime_hizi"] = d["kelime"] / d["konusma_suresi_sn"] * 60
        tum[m] = d.set_index("test_index").sort_index()
    ortak = sorted(set.intersection(*(set(d.index) for d in tum.values())))
    return {m: d.loc[ortak] for m, d in tum.items()}


def main():
    v = yukle()
    ref = v[REFERANS] if REFERANS in v else next(iter(v.values()))
    kon = ref["konusmaci"].to_numpy()
    gruplar = [np.where(kon == k)[0] for k in np.unique(kon)]
    rng = np.random.default_rng(0)
    orneklem = [np.concatenate([gruplar[j] for j in rng.integers(0, len(gruplar), len(gruplar))])
                for _ in range(B)]

    def ga(fonk):
        return np.percentile([fonk(i) for i in orneklem], [2.5, 97.5]).tolist()

    akc, dog = ref["akicilik"].to_numpy(), ref["dogruluk"].to_numpy()
    tablo = []
    for m, d in v.items():
        w, hz, gv = d["wer"].to_numpy(), d["kelime_hizi"].to_numpy(), d["ort_guven"].to_numpy()
        r_ref = v.get(REFERANS)
        satir = {
            "model": m, "parametre_m": MODELLER[m], "kayit": len(d),
            "wer": float(w.mean()), "wer_ga": ga(lambda i: w[i].mean()),
            "hatasiz_oran": float((w == 0).mean()),
            "sure_ms": float(d["sure_sn"].mean() * 1000),
            "rtf": float((d["sure_sn"] / d["ses_suresi_sn"]).mean()),
            "rho_akicilik": rho(hz, akc), "rho_akicilik_ga": ga(lambda i: rho(hz[i], akc[i])),
            "rho_telaffuz": rho(gv, dog), "rho_telaffuz_ga": ga(lambda i: rho(gv[i], dog[i])),
        }
        if m != REFERANS and r_ref is not None:
            wr, hr, gr = r_ref["wer"].to_numpy(), r_ref["kelime_hizi"].to_numpy(), r_ref["ort_guven"].to_numpy()
            satir["fark_wer"] = float(w.mean() - wr.mean())
            satir["fark_wer_ga"] = ga(lambda i: w[i].mean() - wr[i].mean())
            satir["fark_akicilik"] = rho(hz, akc) - rho(hr, akc)
            satir["fark_akicilik_ga"] = ga(lambda i: rho(hz[i], akc[i]) - rho(hr[i], akc[i]))
            satir["fark_telaffuz"] = rho(gv, dog) - rho(gr, dog)
            satir["fark_telaffuz_ga"] = ga(lambda i: rho(gv[i], dog[i]) - rho(gr[i], dog[i]))
        tablo.append(satir)

    (SONUC / "ozet.json").write_text(json.dumps({"referans": REFERANS, "modeller": tablo},
                                                ensure_ascii=False, indent=2, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for t in tablo:
        ax[0].scatter(t["sure_ms"] / 1000, t["wer"] * 100, s=40 + t["parametre_m"] / 4, color="#1F4E89")
        ax[0].annotate(t["model"], (t["sure_ms"] / 1000, t["wer"] * 100), textcoords="offset points",
                       xytext=(-10 if t["model"].startswith("medium") else 10, 8),
                       ha="right" if t["model"].startswith("medium") else "left")
    ax[0].set_xlim(0, max(t["sure_ms"] for t in tablo) / 1000 * 1.15)
    ax[0].set_xlabel("Kayıt başına süre (sn)"); ax[0].set_ylabel("Kelime hata oranı (%)")
    x = np.arange(len(tablo)); w = .38
    ax[1].bar(x - w / 2, [t["rho_akicilik"] for t in tablo], w, color="#D9822B", label="Akıcılık (kelime hızı)")
    ax[1].bar(x + w / 2, [t["rho_telaffuz"] for t in tablo], w, color="#1F4E89", label="Telaffuz (kelime güveni)")
    ax[1].axhline(0.6, ls="--", color="#5B6475"); ax[1].set_xticks(x, [t["model"] for t in tablo])
    ax[1].set_ylabel("Uzman puanıyla Spearman ρ"); ax[1].set_ylim(0, 1); ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(SONUC / "modeller.png", dpi=160); plt.close(fig)

    f2 = lambda x: f"{x:.2f}"
    yz = lambda x: f"%{x * 100:.1f}"
    s = ["# Deney 1d: Whisper model boyutları — sonuçlar", "",
         f"{len(ref)} kayıt (Deney 1b/1c ile aynı), int8, CPU (2 çekirdek). Konuşma süresi her modelde aynı Silero VAD'den.", "",
         "| Model | Parametre | Kelime hata oranı (%95 GA) | Hatasız kayıt | Kayıt başına süre | Gerçek zaman oranı | Akıcılık ρ (%95 GA) | Telaffuz ρ (%95 GA) |",
         "|---|---|---|---|---|---|---|---|"]
    for t in tablo:
        s.append(f"| {t['model']} | {t['parametre_m']} M | {yz(t['wer'])} ({yz(t['wer_ga'][0])}–{yz(t['wer_ga'][1])}) | "
                 f"{yz(t['hatasiz_oran'])} | {t['sure_ms']:.0f} ms | {t['rtf']:.2f} | {f2(t['rho_akicilik'])} "
                 f"({f2(t['rho_akicilik_ga'][0])}–{f2(t['rho_akicilik_ga'][1])}) | {f2(t['rho_telaffuz'])} "
                 f"({f2(t['rho_telaffuz_ga'][0])}–{f2(t['rho_telaffuz_ga'][1])}) |")
    s += ["", f"## {REFERANS} modeline göre farklar (eşleştirilmiş, konuşmacı bazlı bootstrap)", "",
          "| Model | Kelime hata oranı farkı | Akıcılık ρ farkı | Telaffuz ρ farkı |", "|---|---|---|---|"]
    for t in tablo:
        if t["model"] == REFERANS or "fark_wer" not in t:
            continue
        s.append(f"| {t['model']} | {t['fark_wer'] * 100:+.1f} puan ({t['fark_wer_ga'][0] * 100:+.1f} – {t['fark_wer_ga'][1] * 100:+.1f}) | "
                 f"{t['fark_akicilik']:+.3f} ({t['fark_akicilik_ga'][0]:+.3f} – {t['fark_akicilik_ga'][1]:+.3f}) | "
                 f"{t['fark_telaffuz']:+.3f} ({t['fark_telaffuz_ga'][0]:+.3f} – {t['fark_telaffuz_ga'][1]:+.3f}) |")
    s += ["", "Gerçek zaman oranı: işlem süresi ÷ ses süresi; 1'in altı, kayıt süresinden daha hızlı işleniyor demek."]
    (SONUC / "ozet.md").write_text("\n".join(s) + "\n")
    print("\n".join(s))


if __name__ == "__main__":
    main()
