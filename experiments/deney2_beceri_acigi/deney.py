"""Deney 2: Beceri açığı tespiti — anahtar kelime ile anlamsal eşleştirme.

Her CV kendi hedef rolünün ESCO zorunlu öğeleriyle karşılaştırılır. Bir öğe
için kanıt bulunamazsa "eksik" (beceri açığı) sayılır. Ölçüt: eksik beceri
tespitinde kesinlik, duyarlılık ve F1 (başvurudaki Hedef 2: F1 >= 0,80).

Yöntemler
  K1  Anahtar kelime: ESCO tercih edilen adı metinde (hafif kök indirgemeyle) geçiyor mu
  K2  Anahtar kelime + ESCO alternatif adları
  A-* Anlamsal: öğe adları ile CV parçaları arasındaki en yüksek kosinüs benzerliği >= eşik
      (eşik yalnızca geliştirme kümesinde seçilir, test kümesinde sabit kullanılır)
  H-* Birleşik: K2 VEYA anlamsal

Çalıştırma: python deney.py   (ilk çalıştırmada modeller indirilir)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR / "veri"))
from cvler import CVLER  # noqa: E402

SONUC = KLASOR / "sonuclar"
MODELLER = {
    "MiniLM": "sentence-transformers/all-MiniLM-L6-v2",
    "BGE": "BAAI/bge-small-en-v1.5",
    "Çok dilli MiniLM": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
}
B = 2000
DUZ = {"the", "a", "an", "of", "for", "and", "to", "on", "in"}


# ---------------------------------------------------------------- metin işleme

def kok(t: str) -> str:
    """Kaba İngilizce kök indirgeme: prepared/prepare -> prepar, carried/carry -> carry."""
    for ek, yerine in (("ies", "y"), ("ied", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if len(t) > len(ek) + 2 and t.endswith(ek):
            t = t[: -len(ek)] + yerine
            break
    if len(t) > 3 and t.endswith("e"):
        t = t[:-1]
    return t


def belirtec(metin: str) -> list:
    return [kok(t) for t in re.findall(r"[a-z0-9+#]+", metin.lower()) if t not in DUZ]


def geciyor(ifade: str, metin_bel: list) -> bool:
    ib = belirtec(ifade)
    n = len(ib)
    return n > 0 and any(metin_bel[i:i + n] == ib for i in range(len(metin_bel) - n + 1))


def parcalar(metin: str) -> list:
    """CV'yi cümlelere, cümleleri de virgül/iki nokta ile listelenmiş öğelere böler."""
    cumleler = [c.strip() for c in re.split(r"(?<=[.!?])\s+|\n+", metin) if c.strip()]
    ek = []
    for c in cumleler:
        if "," in c or ":" in c:
            ek += [p.strip(" .") for p in re.split(r"[,:;]", c) if len(p.strip(" .")) > 1]
    return cumleler + ek


# ---------------------------------------------------------------- veri

def veriyi_hazirla():
    roller = json.loads((KLASOR / "veri/esco_roller.json").read_text())
    ciftler = []  # (cv, öğe, gerçek_var_mı, ifade_türü)
    hatalar = []
    for cv in CVLER:
        adlar = {o["ad"] for o in roller[cv["rol"]]["zorunlu"]}
        for e in cv["etiket"]:
            if e not in adlar:
                hatalar.append(f"{cv['id']}: '{e}' bu rolün ESCO listesinde yok")
        bel = belirtec(cv["metin"])
        for o in roller[cv["rol"]]["zorunlu"]:
            tur = cv["etiket"].get(o["ad"])
            acik_mi = any(geciyor(a, bel) for a in [o["ad"]] + o["alternatif"])
            if tur == "acik" and not acik_mi:
                hatalar.append(f"{cv['id']}: '{o['ad']}' açık etiketli ama adı metinde yok")
            if tur in ("esanlam", "dolayli") and acik_mi:
                hatalar.append(f"{cv['id']}: '{o['ad']}' {tur} etiketli ama adı metinde geçiyor")
            ciftler.append({"cv": cv["id"], "rol": cv["rol"], "kume": cv["kume"], "oge": o,
                            "var": tur is not None, "tur": tur or "yok"})
    return roller, ciftler, hatalar


# ---------------------------------------------------------------- yöntemler

def anahtar_kelime(ciftler, alternatif: bool):
    cv_bel = {cv["id"]: belirtec(cv["metin"]) for cv in CVLER}
    out = []
    for c in ciftler:
        adlar = [c["oge"]["ad"]] + (c["oge"]["alternatif"] if alternatif else [])
        out.append(any(geciyor(a, cv_bel[c["cv"]]) for a in adlar))
    return np.array(out)


def anlamsal_skor(ciftler, model_adi):
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer(model_adi, device="cpu")
    on = "Represent this sentence for searching relevant passages: " if "bge" in model_adi.lower() else ""
    cv_par = {cv["id"]: parcalar(cv["metin"]) for cv in CVLER}
    cv_vek = {k: m.encode(v, normalize_embeddings=True) for k, v in cv_par.items()}
    oge_vek = {}
    skor = []
    for c in ciftler:
        u = c["oge"]["uri"]
        if u not in oge_vek:
            oge_vek[u] = m.encode([on + a for a in [c["oge"]["ad"]] + c["oge"]["alternatif"]],
                                  normalize_embeddings=True)
        skor.append(float((oge_vek[u] @ cv_vek[c["cv"]].T).max()))
    return np.array(skor)


# ---------------------------------------------------------------- ölçüm

def olc(var_tahmin, gercek_var):
    """Pozitif sınıf = EKSİK (beceri açığı)."""
    t, g = ~var_tahmin, ~gercek_var
    tp, fp, fn = (t & g).sum(), (t & ~g).sum(), (~t & g).sum()
    k = tp / (tp + fp) if tp + fp else 0.0
    d = tp / (tp + fn) if tp + fn else 0.0
    return k, d, (2 * k * d / (k + d) if k + d else 0.0)


def makro_f1(var_tahmin, gercek_var):
    """İki sınıfın (eksik ve var) F1 ortalaması; sınıf dengesizliğinden etkilenmez."""
    f_eksik = olc(var_tahmin, gercek_var)[2]
    f_var = olc(~var_tahmin, ~gercek_var)[2]
    return (f_eksik + f_var) / 2


def bootstrap(fonk, var_tahmin, gercek_var, cv_ids, tohum=0):
    rng = np.random.default_rng(tohum)
    gr = [np.where(cv_ids == c)[0] for c in np.unique(cv_ids)]
    v = []
    for _ in range(B):
        i = np.concatenate([gr[j] for j in rng.integers(0, len(gr), len(gr))])
        v.append(fonk(var_tahmin[i], gercek_var[i]))
    return np.percentile(v, [2.5, 97.5]).tolist()


def bootstrap_f1(var_tahmin, gercek_var, cv_ids, tohum=0):
    rng = np.random.default_rng(tohum)
    gr = [np.where(cv_ids == c)[0] for c in np.unique(cv_ids)]
    v = []
    for _ in range(B):
        i = np.concatenate([gr[j] for j in rng.integers(0, len(gr), len(gr))])
        v.append(olc(var_tahmin[i], gercek_var[i])[2])
    return np.percentile(v, [2.5, 97.5]).tolist()


def esik_sec(skor, gercek):
    adaylar = np.round(np.arange(0.30, 0.90, 0.01), 2)
    f1 = [makro_f1(skor >= e, gercek) for e in adaylar]
    return float(adaylar[int(np.argmax(f1))]), float(max(f1))


# ---------------------------------------------------------------- ana akış

def main():
    roller, ciftler, hatalar = veriyi_hazirla()
    if hatalar:
        print("ETİKET HATALARI:\n  " + "\n  ".join(hatalar))
        raise SystemExit(1)
    SONUC.mkdir(exist_ok=True)

    gercek = np.array([c["var"] for c in ciftler])
    gel = np.array([c["kume"] == "gelistirme" for c in ciftler])
    test = ~gel
    cv_ids = np.array([c["cv"] for c in ciftler])
    turler = np.array([c["tur"] for c in ciftler])
    roller_d = np.array([c["rol"] for c in ciftler])

    yontemler = {"K0 Kıyas: her şey eksik": np.zeros(len(ciftler), bool),
                 "K1 Anahtar kelime": anahtar_kelime(ciftler, False),
                 "K2 Anahtar kelime + alternatif adlar": anahtar_kelime(ciftler, True)}
    esikler, skorlar = {}, {}
    for ad, yol in MODELLER.items():
        s = anlamsal_skor(ciftler, yol)
        skorlar[ad] = s
        e, f1_gel = esik_sec(s[gel], gercek[gel])
        esikler[ad] = {"esik": e, "f1_gelistirme": f1_gel}
        yontemler[f"A {ad}"] = s >= e
        yontemler[f"H {ad} + K2"] = (s >= e) | yontemler["K2 Anahtar kelime + alternatif adlar"]
        print(f"{ad}: geliştirme eşiği {e} (makro F1 {f1_gel:.2f})")

    tablo = []
    for ad, tahmin in yontemler.items():
        k, d, f1 = olc(tahmin[test], gercek[test])
        satir = {"yontem": ad, "kesinlik": k, "duyarlilik": d, "f1": f1,
                 "f1_ga": bootstrap_f1(tahmin[test], gercek[test], cv_ids[test]),
                 "makro_f1": makro_f1(tahmin[test], gercek[test]),
                 "makro_ga": bootstrap(makro_f1, tahmin[test], gercek[test], cv_ids[test]),
                 "var_bulma": float(tahmin[test & gercek].mean())}
        for tur in ("acik", "esanlam", "dolayli"):
            m = test & (turler == tur)
            satir[f"bulunan_{tur}"] = float(tahmin[m].mean()) if m.any() else np.nan
        m = test & ~gercek
        satir["yanlis_var"] = float(tahmin[m].mean())
        for r in roller:
            m = test & (roller_d == r)
            satir[f"f1_{r}"] = olc(tahmin[m], gercek[m])[2]
        tablo.append(satir)

    # Belirsiz bant: eşiğin ±0,05 yakınındaki kararlar (LLM doğrulamasına gidecek pay)
    bant = {}
    for ad, s in skorlar.items():
        e = esikler[ad]["esik"]
        yakin = test & (np.abs(s - e) < 0.05)
        disarida = test & ~yakin
        bant[ad] = {"oran": float(yakin.sum() / test.sum()),
                    "bant_disi_f1": olc((s >= e)[disarida], gercek[disarida])[2],
                    "bant_ici_dogruluk": float(((s >= e) == gercek)[yakin].mean()) if yakin.any() else np.nan}

    ozet = {"cv_sayisi": {"gelistirme": int(len({c['cv'] for c in ciftler if c['kume'] == 'gelistirme'})),
                          "test": int(len({c['cv'] for c in ciftler if c['kume'] == 'test'}))},
            "karar_sayisi_test": int(test.sum()), "eksik_orani_test": float((~gercek[test]).mean()),
            "tur_dagilimi_test": {t: int((turler[test] == t).sum()) for t in ("acik", "esanlam", "dolayli", "yok")},
            "esikler": esikler, "yontemler": tablo, "belirsiz_bant": bant}
    (SONUC / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2, default=float))

    kararlar = [{"cv": c["cv"], "rol": c["rol"], "kume": c["kume"], "oge": c["oge"]["ad"], "gercek": c["tur"],
                 **{f"skor_{a}": round(float(s[i]), 3) for a, s in skorlar.items()},
                 **{a: bool(t[i]) for a, t in yontemler.items()}} for i, c in enumerate(ciftler)]
    import csv
    with (SONUC / "kararlar.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kararlar[0]))
        w.writeheader(); w.writerows(kararlar)

    f2 = lambda v: f"{v:.2f}"
    yz = lambda v: f"%{v * 100:.0f}"
    s = ["# Deney 2: Beceri açığı tespiti — sonuçlar", "",
         f"Test kümesi: {ozet['cv_sayisi']['test']} CV, {test.sum()} rol gereksinimi kararı "
         f"(%{ozet['eksik_orani_test'] * 100:.0f}'i gerçekten eksik). Geliştirme kümesi: "
         f"{ozet['cv_sayisi']['gelistirme']} CV (yalnızca eşik seçimi).",
         f"Var olan becerilerin ifade türü (test): {ozet['tur_dagilimi_test']}.", "",
         "## Eksik beceri tespiti", "",
         "Eksik F1: pozitif sınıf = eksik (başvurudaki Hedef 2 ölçütü). Makro F1: eksik ve var sınıflarının F1 ortalaması.",
         "Güven aralıkları CV bazlı bootstrap ile.", "",
         "| Yöntem | Eksik F1 | %95 GA | Makro F1 | %95 GA | Var olanı bulma (toplam) | açık / eş anlamlı / dolaylı | Eksiğe 'var' deme |",
         "|---|---|---|---|---|---|---|---|"]
    for r in tablo:
        s.append(f"| {r['yontem']} | {f2(r['f1'])} | {f2(r['f1_ga'][0])} – {f2(r['f1_ga'][1])} | **{f2(r['makro_f1'])}** | "
                 f"{f2(r['makro_ga'][0])} – {f2(r['makro_ga'][1])} | {yz(r['var_bulma'])} | {yz(r['bulunan_acik'])} / "
                 f"{yz(r['bulunan_esanlam'])} / {yz(r['bulunan_dolayli'])} | {yz(r['yanlis_var'])} |")
    s += ["", "## Rol bazında eksik F1 (test)", "", "| Yöntem | " + " | ".join(roller[r]["tr"] for r in roller) + " |",
          "|---|" + "---|" * len(roller)]
    for r in tablo:
        s.append(f"| {r['yontem']} | " + " | ".join(f2(r[f'f1_{x}']) for x in roller) + " |")
    s += ["", "## Anlamsal yöntemler: eşik ve belirsiz bant", "",
          "| Model | Eşik (geliştirmede makro F1'e göre) | Belirsiz bant (eşik ±0,05) payı | Bant içi doğruluk | Bant dışı F1 |",
          "|---|---|---|---|---|"]
    for a in skorlar:
        s.append(f"| {a} | {esikler[a]['esik']} | {yz(bant[a]['oran'])} | {yz(bant[a]['bant_ici_dogruluk'])} | "
                 f"{f2(bant[a]['bant_disi_f1'])} |")
    (SONUC / "ozet.md").write_text("\n".join(s) + "\n")
    print("\n".join(s))


if __name__ == "__main__":
    main()
