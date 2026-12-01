"""Deney 1c analizi: telaffuz (Whisper güveni) ve duraklama eşiği duyarlılığı.

Girdi: sonuclar/olcumler.jsonl (olcum.py üretir). Ses işlemez; saniyeler sürer.
Çıktılar sonuclar/ altına: ozet.md, ozet.json, telaffuz.csv, esik.csv, grafikler.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

KLASOR = Path(__file__).resolve().parent
SONUC = KLASOR / "sonuclar"
B = 2000
ESIKLER = [0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0]
HATALI_KELIME = 7  # uzman kelime doğruluğu < 7: belirgin telaffuz hatası


def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = ~(np.isnan(a) | np.isnan(b))
    if m.sum() < 3 or np.ptp(a[m]) == 0 or np.ptp(b[m]) == 0:
        return np.nan
    return spearmanr(a[m], b[m]).statistic


def kismi_rho(x, y, z):
    """z sabit tutulduğunda x ile y arasındaki kısmi Spearman korelasyonu."""
    x, y, z = (rankdata(v) for v in (x, y, z))
    rxy, rxz, ryz = (np.corrcoef(a, b)[0, 1] for a, b in ((x, y), (x, z), (y, z)))
    return (rxy - rxz * ryz) / np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))


def auc(skor_pozitif, skor_negatif):
    """Pozitif sınıfın daha DÜŞÜK skor alma olasılığı (Mann-Whitney)."""
    tum = np.concatenate([skor_pozitif, skor_negatif])
    r = rankdata(tum)
    n1, n2 = len(skor_pozitif), len(skor_negatif)
    u = r[:n1].sum() - n1 * (n1 + 1) / 2
    return 1 - u / (n1 * n2)


def bootstrap(gruplar, fonk, tohum=0):
    """Konuşmacılar yeniden örneklenir; fonk(indeks dizisi) -> sayı."""
    rng = np.random.default_rng(tohum)
    k = len(gruplar)
    v = []
    for _ in range(B):
        sec = np.concatenate([gruplar[i] for i in rng.integers(0, k, k)])
        v.append(fonk(sec))
    return np.nanpercentile(v, [2.5, 97.5])


def main():
    satirlar = [json.loads(s) for s in (SONUC / "olcumler.jsonl").read_text().splitlines() if s.strip()]
    df = pd.DataFrame(satirlar)
    gruplar = [np.asarray(g) for g in df.groupby("konusmaci").indices.values()]

    # ---------------- cümle düzeyi telaffuz ölçütleri
    g = df["kelime_guveni"]
    df["ort_guven"] = g.map(lambda v: np.mean(v) if v else np.nan)
    df["min_guven"] = g.map(lambda v: np.min(v) if v else np.nan)
    df["dusuk_guven_orani"] = g.map(lambda v: np.mean(np.asarray(v) < 0.5) if v else np.nan)
    df["hizali_ort_guven"] = df["hizali"].map(lambda h: np.mean([c[2] for c in h]) if h else np.nan)
    df["eksi_wer"] = -df["wer"]

    olcutler = [
        ("ort_guven", "Ortalama kelime güveni", "metin bilinmeden"),
        ("min_guven", "En düşük kelime güveni", "metin bilinmeden"),
        ("dusuk_guven_orani", "Güveni < 0,5 kelime oranı", "metin bilinmeden"),
        ("avg_logprob", "Segment ortalama log-olasılığı", "metin bilinmeden"),
        ("hizali_ort_guven", "Okunan kelimelerin ortalama güveni (kayıp kelime = 0)", "okunan metinle"),
        ("eksi_wer", "Kelime doğruluğu (−WER)", "okunan metinle"),
    ]
    tel = []
    for s, ad, tur in olcutler:
        x = df[s].to_numpy(float)
        tel.append({
            "olcut": s, "ad": ad, "tur": tur,
            "rho_dogruluk": rho(x, df["dogruluk"]),
            "ga": bootstrap(gruplar, lambda i: rho(x[i], df["dogruluk"].to_numpy()[i])).tolist(),
            "rho_akicilik": rho(x, df["akicilik"]),
            "kismi_rho": kismi_rho(x, df["dogruluk"].to_numpy(float), df["akicilik"].to_numpy(float)),
        })
    tel = pd.DataFrame(tel)
    dog_akc = rho(df["dogruluk"], df["akicilik"])

    # Ayırt edici geçerlilik: her ölçüt diğer boyut sabitken kendi boyutunu izliyor mu?
    dz, da = df["dogruluk"].to_numpy(float), df["akicilik"].to_numpy(float)
    og = df["ort_guven"].to_numpy(float)
    dur = df["vad_bosluk"].map(lambda v: sum(b >= 0.3 for b in v)).to_numpy(float)
    ayirt = {
        "guven_dogruluk_akicilik_sabit": kismi_rho(og, dz, da),
        "guven_ga": bootstrap(gruplar, lambda i: kismi_rho(og[i], dz[i], da[i])).tolist(),
        "duraklama_akicilik_dogruluk_sabit": kismi_rho(dur, da, dz),
        "duraklama_ga": bootstrap(gruplar, lambda i: kismi_rho(dur[i], da[i], dz[i])).tolist(),
    }

    # ---------------- kelime düzeyi
    kel = pd.DataFrame([(r.konusmaci, c[0], c[1], c[2], c[3])
                        for r in df.itertuples() for c in r.hizali],
                       columns=["konusmaci", "kelime", "uzman", "guven", "durum"])
    kgr = [np.asarray(v) for v in kel.groupby("konusmaci").indices.values()]
    ku, kg = kel["uzman"].to_numpy(float), kel["guven"].to_numpy(float)
    hatali = ku < HATALI_KELIME
    kelime = {
        "n_kelime": int(len(kel)),
        "hatali_kelime": int(hatali.sum()),
        "rho": rho(kg, ku),
        "rho_ga": bootstrap(kgr, lambda i: rho(kg[i], ku[i])).tolist(),
        "auc": auc(kg[hatali], kg[~hatali]),
        "auc_ga": bootstrap(kgr, lambda i: auc(kg[i][ku[i] < HATALI_KELIME],
                                               kg[i][ku[i] >= HATALI_KELIME])
                            if (ku[i] < HATALI_KELIME).any() else np.nan).tolist(),
        "durum_dagilimi": kel["durum"].value_counts().to_dict(),
        "ort_guven_hatali": float(kg[hatali].mean()),
        "ort_guven_dogru": float(kg[~hatali].mean()),
    }
    # Güven eşiğiyle hatalı kelime yakalama
    yakalama = []
    for e in (0.3, 0.5, 0.7):
        tahmin = kg < e
        tp = (tahmin & hatali).sum()
        yakalama.append({"esik": e,
                         "kesinlik": tp / max(1, tahmin.sum()),
                         "duyarlilik": tp / max(1, hatali.sum())})
    kelime["yakalama"] = yakalama

    # ---------------- duraklama eşiği duyarlılığı
    esik = []
    for e in ESIKLER:
        for kaynak, sutun in (("VAD", "vad_bosluk"), ("Whisper", "whisper_bosluk")):
            say = df[sutun].map(lambda v: sum(b >= e for b in v)).to_numpy(float)
            bant = df["akicilik"].map(lambda f: "3–5" if f <= 5 else ("6–7" if f <= 7 else "8–10"))
            oran = pd.Series(say > 0).groupby(bant.values).mean() * 100
            esik.append({"esik_sn": e, "kaynak": kaynak, "rho": rho(say, df["akicilik"]),
                         "ga": bootstrap(gruplar, lambda i: rho(say[i], df["akicilik"].to_numpy()[i])).tolist(),
                         "duraklamali_kayit": int((say > 0).sum()),
                         "bant_3_5": oran.get("3–5", np.nan), "bant_6_7": oran.get("6–7", np.nan),
                         "bant_8_10": oran.get("8–10", np.nan)})
    esik = pd.DataFrame(esik)

    # ---------------- grafikler
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4))
    for k, renk in (("VAD", "#D9822B"), ("Whisper", "#1F4E89")):
        s = esik[esik.kaynak == k]
        ax.plot(s.esik_sn, s.rho.abs(), "o-", color=renk, label=k)
        ax.fill_between(s.esik_sn, [abs(a[1]) for a in s.ga], [abs(a[0]) for a in s.ga],
                        color=renk, alpha=.15)
    ax.set_xlabel("Duraklama eşiği (sn)"); ax.set_ylabel("|ρ| uzman akıcılık puanı")
    ax.legend(); fig.tight_layout(); fig.savefig(SONUC / "esik_duyarliligi.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    kutular = [kg[ku == d] for d in sorted(np.unique(ku))]
    ax.boxplot(kutular, showfliers=False)
    ax.set_xticks(range(1, len(kutular) + 1), [f"{int(d)}" for d in sorted(np.unique(ku))])
    ax.set_xlabel("Uzmanın kelime doğruluk puanı"); ax.set_ylabel("Whisper kelime güveni")
    fig.tight_layout(); fig.savefig(SONUC / "kelime_guveni.png", dpi=160); plt.close(fig)

    # ---------------- kaydet
    df.drop(columns=["hizali", "kelime_guveni", "vad_bosluk", "whisper_bosluk"]).to_csv(
        SONUC / "telaffuz_kayitlar.csv", index=False)
    tel.to_csv(SONUC / "telaffuz.csv", index=False)
    esik.to_csv(SONUC / "esik.csv", index=False)
    ozet = {"kayit": len(df), "konusmaci": int(df.konusmaci.nunique()),
            "rho_dogruluk_akicilik": dog_akc, "telaffuz": tel.to_dict("records"),
            "kelime": kelime, "esik": esik.to_dict("records"), "ayirt_edici": ayirt,
            "whisper_ms_kayit": float(df.sure_whisper_sn.mean() * 1000)}
    (SONUC / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2, default=float))

    f2 = lambda v: f"{v:.2f}"
    sat = ["# Deney 1c: Telaffuz ve duraklama eşiği — sonuçlar", "",
           f"{len(df)} kayıt, {df.konusmaci.nunique()} konuşmacı (Deney 1b ile aynı kayıtlar). "
           f"Uzman doğruluk ve akıcılık puanları arasında ρ = {f2(dog_akc)}.", "",
           "## Cümle düzeyi: uzman telaffuz doğruluğu puanıyla uyum", "",
           "| Ölçüt | Gerekli bilgi | ρ (doğruluk) | %95 GA | ρ (akıcılık) | Kısmi ρ (akıcılık sabit) |",
           "|---|---|---|---|---|---|"]
    for _, r in tel.iterrows():
        sat.append(f"| {r['ad']} | {r['tur']} | {f2(r.rho_dogruluk)} | {f2(r.ga[0])} – {f2(r.ga[1])} | "
                   f"{f2(r.rho_akicilik)} | {f2(r.kismi_rho)} |")
    a = ayirt
    sat += ["", "**Ayırt edici geçerlilik (kısmi Spearman):** ortalama kelime güveni ile doğruluk, akıcılık sabitken "
            f"{f2(a['guven_dogruluk_akicilik_sabit'])} (%95 GA {f2(a['guven_ga'][0])} – {f2(a['guven_ga'][1])}); "
            "VAD duraklama sayısı ile akıcılık, doğruluk sabitken "
            f"{f2(a['duraklama_akicilik_dogruluk_sabit'])} (%95 GA {f2(a['duraklama_ga'][0])} – {f2(a['duraklama_ga'][1])})."]
    k = kelime
    sat += ["", "## Kelime düzeyi", "",
            f"{k['n_kelime']} hizalanmış kelime, {k['hatali_kelime']} tanesi uzmanca hatalı (puan < {HATALI_KELIME}). "
            f"Durumlar: {k['durum_dagilimi']}.", "",
            f"- Kelime güveni ile uzman kelime puanı: ρ = {f2(k['rho'])} (%95 GA {f2(k['rho_ga'][0])} – {f2(k['rho_ga'][1])})",
            f"- Hatalı kelimeyi ayırt etme (AUC): {f2(k['auc'])} (%95 GA {f2(k['auc_ga'][0])} – {f2(k['auc_ga'][1])})",
            f"- Ortalama güven: hatalı kelimelerde {f2(k['ort_guven_hatali'])}, doğrularda {f2(k['ort_guven_dogru'])}", "",
            "| Güven eşiği | Kesinlik | Duyarlılık |", "|---|---|---|"]
    for y in k["yakalama"]:
        sat.append(f"| < {y['esik']} | {y['kesinlik']:.2f} | {y['duyarlilik']:.2f} |")
    sat += ["", "## Duraklama eşiği duyarlılığı (uzman akıcılık puanıyla ρ)", "",
            "| Eşik (sn) | Kaynak | ρ | %95 GA | Duraklamalı kayıt | %≥1 duraklama: 3–5 / 6–7 / 8–10 |",
            "|---|---|---|---|---|---|"]
    for _, r in esik.iterrows():
        sat.append(f"| {r.esik_sn} | {r.kaynak} | {f2(r.rho)} | {f2(r.ga[0])} – {f2(r.ga[1])} | "
                   f"{r.duraklamali_kayit} | {r.bant_3_5:.0f} / {r.bant_6_7:.0f} / {r.bant_8_10:.0f} |")
    (SONUC / "ozet.md").write_text("\n".join(sat) + "\n")
    print("\n".join(sat))


if __name__ == "__main__":
    main()
