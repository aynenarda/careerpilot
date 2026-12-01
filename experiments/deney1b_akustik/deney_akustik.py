"""Deney 1b: Metne dönüştürmeden (akustik) akıcılık ölçümü.

Deney 1 ile aynı veri (speechocean762 test, yetişkinler, 400 kayıt, tohum 42),
aynı duraklama tanımı (Silero VAD, >= 0,3 sn) ve aynı istatistik
(Spearman ρ, konuşmacı bazlı bootstrap %95 GA). Tek fark: konuşma hızı
Whisper'ın kelime sayısından değil, sesteki hece çekirdeklerinden hesaplanır.

En adil karşılaştırma için Deney 1'in kayıt bazlı sonuç CSV'sini verin;
o zaman birebir aynı kayıtlar kullanılır ve iki yöntem aynı satırlarda
kıyaslanır:

  python deney_akustik.py --deney1-csv ../deney1_akicilik/sonuclar.csv \
      --id-sutunu <kayıt kimliği sütunu> --hiz-sutunu <kelime/dk sütunu>

Gerekenler (Deney 1'de zaten kurulu): numpy scipy pandas soundfile
matplotlib faster-whisper datasets
"""

from __future__ import annotations

import argparse
import io
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from akustik_olcutler import (Ayarlar, ingilizce_hece_tahmini, mono_16k, olc,
                              silero_segmentleri, HEDEF_SR)


# ---------------------------------------------------------------- veri

YEREL_PARQUET = Path(__file__).resolve().parent / "veri/data/test-00000-of-00001.parquet"


def veri_yukle(min_yas: int) -> pd.DataFrame:
    import soundfile as sf  # noqa: F401  (erken hata için)

    if YEREL_PARQUET.exists():  # klasöre indirilmiş kopya
        ds = pd.read_parquet(YEREL_PARQUET).to_dict("records")
    else:
        from datasets import Audio, load_dataset
        ds = load_dataset("mispeech/speechocean762", split="test")
        ds = ds.cast_column("audio", Audio(decode=False))  # torchcodec gerektirmesin
    satirlar = []
    for i, r in enumerate(ds):
        yol = (r["audio"] or {}).get("path") or ""
        satirlar.append({
            "test_index": i,
            "kayit_id": Path(yol).stem if yol else f"test_{i}",
            "konusmaci": str(r["speaker"]),
            "yas": int(r["age"]),
            "metin": r["text"],
            "akicilik": float(r["fluency"]),
            "_ses": r["audio"]["bytes"],
        })
    df = pd.DataFrame(satirlar)
    return df[df["yas"] >= min_yas].reset_index(drop=True)


def secim(df: pd.DataFrame, args) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    if not args.deney1_csv:
        print("UYARI: --deney1-csv verilmedi; kayıtlar yeniden örnekleniyor "
              f"(n={args.n}, tohum={args.tohum}). Deney 1 ile birebir aynı "
              "kayıtlar olmayabilir.")
        return df.sample(n=min(args.n, len(df)), random_state=args.tohum), None

    # Kimlik metin olarak okunur: "000010011" gibi dosya adları sayıya dönüşmesin
    d1 = pd.read_csv(args.deney1_csv, dtype={args.id_sutunu: str})
    if args.id_sutunu not in d1.columns:
        raise SystemExit(f"'{args.id_sutunu}' sütunu yok. Sütunlar: {list(d1.columns)}")

    def norm(s: pd.Series) -> pd.Series:  # yol/uzantı/büyük-küçük harf farkını sil
        return s.astype(str).str.strip().map(lambda v: Path(v).stem.lower())

    d1[args.id_sutunu] = norm(d1[args.id_sutunu])
    kimlikler = d1[args.id_sutunu]
    # Kimlik hangi alanla eşleşiyor? (dosya adı mı, test sırası mı)
    adaylar = {"kayit_id": norm(df["kayit_id"]),
               "test_index": df["test_index"].astype(str)}
    alan = max(adaylar, key=lambda k: kimlikler.isin(adaylar[k]).sum())
    eslesen = kimlikler.isin(adaylar[alan]).sum()
    print(f"Deney 1 CSV: {len(d1)} satır, {eslesen} tanesi '{alan}' ile eşleşti.")
    if eslesen < len(d1):
        print("UYARI: eşleşmeyen satırlar atlanacak.")
    sec = df[adaylar[alan].isin(set(kimlikler))].copy()

    yeniden = {args.id_sutunu: "_d1_id"}
    if args.hiz_sutunu:
        yeniden[args.hiz_sutunu] = "whisper_kelime_hizi"
    if args.duraklama_sutunu:
        yeniden[args.duraklama_sutunu] = "deney1_duraklama"
    d1 = d1.rename(columns=yeniden)[list(yeniden.values())]
    d1["_d1_id"] = d1["_d1_id"].astype(str)
    sec["_d1_id"] = sec[alan].astype(str)
    return sec, d1


# ---------------------------------------------------------------- ölçüm

DOLGU = {"um", "uh", "er", "erm", "ah", "eh", "hmm", "mm", "uhm", "hm"}
_WHISPER = None


def _kelimeler(metin: str) -> list:
    import re
    return re.findall(r"[a-z]+(?:'[a-z]+)?", metin.lower())


def kelime_hata_orani(ref: str, hip: str) -> float:
    r, h = _kelimeler(ref), _kelimeler(hip)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        onceki, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            gecici = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, onceki + (r[i - 1] != h[j - 1]))
            onceki = gecici
    return d[len(h)] / max(1, len(r))


def whisper_olc(x: np.ndarray, metin: str, span: float, ay: Ayarlar) -> dict:
    """Deney 1'in metin tabanlı yöntemi: Whisper small.en, int8, CPU."""
    global _WHISPER
    if _WHISPER is None:
        from faster_whisper import WhisperModel
        _WHISPER = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = _WHISPER.transcribe(x.astype(np.float32), language="en",
                                  word_timestamps=True, beam_size=5,
                                  condition_on_previous_text=False)
    kelimeler = [w for s in segs for w in (s.words or [])]
    temiz = [(w, _kelimeler(w.word)) for w in kelimeler]
    temiz = [(w, k) for w, k in temiz if k]
    n = sum(len(k) for _, k in temiz)
    dolgu = sum(1 for _, k in temiz for t in k if t in DOLGU)
    bosluklar = [temiz[i + 1][0].start - temiz[i][0].end for i in range(len(temiz) - 1)]
    metin_hip = " ".join(w.word for w, _ in temiz)
    return {
        "whisper_metin": metin_hip.strip(),
        "whisper_kelime": n,
        "whisper_kelime_hizi": n / span * 60 if span and span > 0 and n else np.nan,
        "whisper_duraklama": sum(g >= ay.min_duraklama_sn for g in bosluklar),
        "whisper_dolgu_orani": dolgu / n if n else np.nan,
        "whisper_dolgu": dolgu,
        "kelime_hata_orani": kelime_hata_orani(metin, metin_hip),
    }


def kaydi_olc(ses_bayt: bytes, args, ay: Ayarlar, metin: str = "") -> dict:
    import soundfile as sf

    x, sr = sf.read(io.BytesIO(ses_bayt), always_2d=False)
    x = mono_16k(x, sr)
    t0 = time.perf_counter()

    if args.vad == "silero":
        seg = silero_segmentleri(x, HEDEF_SR, args.vad_min_sessizlik_ms,
                                 args.vad_pad_ms, args.vad_esik)
        s = olc(x, HEDEF_SR, ay, segmentler=seg, kaynak="silero")
    else:
        s = olc(x, HEDEF_SR, ay)
    s_yog = olc(x, HEDEF_SR, ay)  # tamamen modelsiz (Praat tarzı) duraklama

    sure, fon = s.konusma_suresi, s.fonasyon_suresi
    gecerli = s.hece_sayisi > 0 and sure and sure > 0
    t_akustik = time.perf_counter() - t0
    ek = {}
    if args.whisper:
        t1 = time.perf_counter()
        ek = whisper_olc(x, metin, sure, ay)
        ek["sure_whisper_sn"] = time.perf_counter() - t1
    return {**ek, "sure_akustik_sn": t_akustik,
        "hece": s.hece_sayisi,
        "konusma_suresi_sn": sure,
        "fonasyon_suresi_sn": fon,
        "hece_hizi_dk": s.hece_sayisi / sure * 60 if gecerli else np.nan,
        "artikulasyon_hizi_dk": s.hece_sayisi / fon * 60 if gecerli and fon else np.nan,
        "duraklama_vad": s.duraklama_sayisi,
        "duraklama_toplam_sn": s.duraklama_toplam_sn,
        "duraklama_yogunluk": s_yog.duraklama_sayisi,
        "ort_akis_uzunlugu": s.hece_sayisi / (s.duraklama_sayisi + 1),
        "fonasyon_orani": fon / sure if gecerli else np.nan,
    }


# ---------------------------------------------------------------- istatistik

def rho(a, b):
    m = ~(np.isnan(a) | np.isnan(b))
    if m.sum() < 3 or np.std(a[m]) == 0 or np.std(b[m]) == 0:
        return np.nan
    return spearmanr(a[m], b[m]).statistic


def konusmaci_bootstrap(df, sutun, hedef="akicilik", B=2000, tohum=0, fark_sutunu=None):
    """Konuşmacılar yeniden örneklenir (aynı kişinin kayıtları bağımlı)."""
    rng = np.random.default_rng(tohum)
    gruplar = [g for _, g in df.groupby("konusmaci")]
    degerler = []
    for _ in range(B):
        ornek = pd.concat([gruplar[i] for i in rng.integers(0, len(gruplar), len(gruplar))])
        r = rho(ornek[sutun].to_numpy(float), ornek[hedef].to_numpy(float))
        if fark_sutunu:
            r = abs(r) - abs(rho(ornek[fark_sutunu].to_numpy(float),
                                 ornek[hedef].to_numpy(float)))
        degerler.append(r)
    return np.nanpercentile(degerler, [2.5, 97.5])


def z(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / s.std(ddof=0)


def bant(f: float) -> str:
    return "3–5" if f <= 5 else ("6–7" if f <= 7 else "8–10")


# ---------------------------------------------------------------- grafik

def grafikler(df: pd.DataFrame, klasor: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(df["akicilik"] + rng.uniform(-.2, .2, len(df)), df["hece_hizi_dk"],
               s=10, alpha=.5)
    ax.set_xlabel("Uzman akıcılık puanı (0–10)")
    ax.set_ylabel("Hece hızı (hece/dk)")
    ax.set_title("Akustik konuşma hızı ve uzman puanı")
    fig.tight_layout(); fig.savefig(klasor / "hece_hizi_vs_akicilik.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.5, 4.5))
    ax.scatter(df["ref_hece"], df["hece"], s=10, alpha=.5)
    m = max(df["ref_hece"].max(), df["hece"].max())
    ax.plot([0, m], [0, m], "k--", lw=1)
    ax.set_xlabel("Referans cümledeki hece (tahmini)")
    ax.set_ylabel("Sesten bulunan hece")
    ax.set_title("Hece çekirdeği tespiti doğrulaması")
    fig.tight_layout(); fig.savefig(klasor / "hece_dogrulama.png", dpi=160)
    plt.close(fig)

    if "whisper_kelime_hizi" in df:
        fig, ax = plt.subplots(figsize=(4.5, 4.5))
        ax.scatter(df["whisper_kelime_hizi"], df["hece_hizi_dk"], s=10, alpha=.5)
        ax.set_xlabel("Deney 1: Whisper kelime hızı (kelime/dk)")
        ax.set_ylabel("Deney 1b: hece hızı (hece/dk)")
        ax.set_title("İki hız ölçümü aynı kayıtlarda")
        fig.tight_layout(); fig.savefig(klasor / "whisper_vs_akustik.png", dpi=160)
        plt.close(fig)


# ---------------------------------------------------------------- ana akış

def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n", type=int, default=400)
    p.add_argument("--tohum", type=int, default=42)
    p.add_argument("--min-yas", type=int, default=18)
    p.add_argument("--deney1-csv")
    p.add_argument("--id-sutunu", default="kayit_id")
    p.add_argument("--hiz-sutunu", help="Deney 1'deki Whisper kelime/dk sütunu")
    p.add_argument("--duraklama-sutunu", help="Deney 1'deki duraklama sayısı sütunu")
    p.add_argument("--vad", choices=["silero", "yogunluk"], default="silero")
    p.add_argument("--vad-min-sessizlik-ms", type=int, default=100)
    p.add_argument("--vad-pad-ms", type=int, default=30)
    p.add_argument("--vad-esik", type=float, default=0.5)
    p.add_argument("--whisper", action="store_true",
                   help="Metin tabanlı yöntemi (Deney 1) de aynı kayıtlarda çalıştır")
    p.add_argument("--onbellek", help="Kayıt bazlı ölçümlerin biriktiği jsonl (devam için)")
    p.add_argument("--zaman-siniri", type=float, default=0,
                   help="Bu kadar saniye sonra kaydedip çık (çıkış kodu 3)")
    p.add_argument("--bootstrap", type=int, default=2000)
    p.add_argument("--cikti", default="sonuclar")
    args = p.parse_args()

    if args.vad == "silero":
        try:
            import faster_whisper.vad  # noqa: F401
        except ImportError:
            print("UYARI: faster-whisper yok; duraklamalar yoğunluk eşiğinden ölçülecek.")
            args.vad = "yogunluk"

    cikti = Path(args.cikti); cikti.mkdir(parents=True, exist_ok=True)
    ay = Ayarlar()
    df = veri_yukle(args.min_yas)
    df, d1 = secim(df, args)
    print(f"{len(df)} kayıt, {df['konusmaci'].nunique()} konuşmacı "
          f"(yaş {df['yas'].min()}–{df['yas'].max()})")

    t0 = time.time()
    onbellek = {}
    ob_yol = Path(args.onbellek) if args.onbellek else None
    if ob_yol and ob_yol.exists():
        for satir in ob_yol.read_text().splitlines():
            if satir.strip():
                d = json.loads(satir)
                onbellek[d.pop("_k")] = d
    yeni = 0
    for k, (ti, ses, metin) in enumerate(zip(df["test_index"], df["_ses"], df["metin"]), 1):
        if int(ti) in onbellek:
            continue
        d = kaydi_olc(ses, args, ay, metin)
        d = {a: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for a, v in d.items()}
        onbellek[int(ti)] = d
        yeni += 1
        if ob_yol:
            with ob_yol.open("a") as f:
                f.write(json.dumps({"_k": int(ti), **d}) + "\n")
        if k % 25 == 0:
            print(f"  {len(onbellek)}/{len(df)}  ({time.time() - t0:.0f} sn)", flush=True)
        if args.zaman_siniri and time.time() - t0 > args.zaman_siniri:
            print(f"DEVAM: {len(onbellek)}/{len(df)} kayıt tamam; tekrar çalıştırın.")
            raise SystemExit(3)
    olcumler = [onbellek[int(ti)] for ti in df["test_index"]]
    sure = float(sum(o.get("sure_akustik_sn", 0) + o.get("sure_whisper_sn", 0) for o in olcumler))
    df = pd.concat([df.drop(columns="_ses").reset_index(drop=True),
                    pd.DataFrame(olcumler)], axis=1)

    df["ref_kelime"] = df["metin"].str.split().str.len()
    df["ref_hece"] = df["metin"].map(ingilizce_hece_tahmini)
    df["referans_kelime_hizi"] = df["ref_kelime"] / df["konusma_suresi_sn"] * 60
    df["birlesik_akustik"] = z(df["hece_hizi_dk"]) - z(df["duraklama_vad"])
    df["bant"] = df["akicilik"].map(bant)

    if d1 is not None:
        df = df.merge(d1, on="_d1_id", how="left")
    if "whisper_kelime_hizi" in df:
        df["birlesik_whisper_metin"] = (z(df["whisper_kelime_hizi"])
                                        - z(df["duraklama_vad"]))

    # --- korelasyon tablosu
    olcutler = [
        ("hece_hizi_dk", "Hece hızı (akustik)"),
        ("artikulasyon_hizi_dk", "Artikülasyon hızı (akustik, duraklamasız)"),
        ("duraklama_vad", "Duraklama sayısı (Silero VAD)" if args.vad == "silero"
         else "Duraklama sayısı (yoğunluk eşiği; Silero yok)"),
        ("duraklama_yogunluk", "Duraklama sayısı (yoğunluk eşiği, modelsiz)"),
        ("duraklama_toplam_sn", "Toplam duraklama süresi"),
        ("ort_akis_uzunlugu", "Ortalama akış uzunluğu (hece/akış)"),
        ("fonasyon_orani", "Fonasyon oranı"),
        ("birlesik_akustik", "Birleşik: z(hece hızı) − z(duraklama)"),
        ("referans_kelime_hizi", "Referans: doğru metinden kelime hızı"),
        ("whisper_kelime_hizi", "Metin: Whisper kelime hızı"),
        ("whisper_duraklama", "Metin: Whisper zaman damgasından duraklama"),
        ("whisper_dolgu_orani", "Metin: dolgu kelime oranı"),
        ("birlesik_whisper_metin", "Metin: z(Whisper hızı) − z(duraklama)"),
    ]
    tablo = []
    for s, ad in olcutler:
        if s not in df:
            continue
        r = rho(df[s].to_numpy(float), df["akicilik"].to_numpy(float))
        lo, hi = konusmaci_bootstrap(df, s, B=args.bootstrap)
        tablo.append({"olcut": s, "ad": ad, "rho": r, "ga_alt": lo, "ga_ust": hi,
                      "n": int(df[s].notna().sum())})
    tablo = pd.DataFrame(tablo)

    fark = None
    if "whisper_kelime_hizi" in df:
        lo, hi = konusmaci_bootstrap(df, "hece_hizi_dk", B=args.bootstrap,
                                     fark_sutunu="whisper_kelime_hizi")
        r_a = tablo.set_index("olcut").loc["hece_hizi_dk", "rho"]
        r_w = tablo.set_index("olcut").loc["whisper_kelime_hizi", "rho"]
        fark = {"rho_akustik": r_a, "rho_whisper": r_w, "fark": abs(r_a) - abs(r_w),
                "ga": [lo, hi],
                "iki_hiz_arasi_rho": rho(df["hece_hizi_dk"].to_numpy(float),
                                         df["whisper_kelime_hizi"].to_numpy(float))}

    metin_ozet = None
    if "kelime_hata_orani" in df:
        metin_ozet = {"ortalama_kelime_hata_orani": float(df["kelime_hata_orani"].mean()),
                      "dolgu_iceren_kayit": int((df["whisper_dolgu"] > 0).sum()),
                      "whisper_duraklamali_kayit": int((df["whisper_duraklama"] > 0).sum()),
                      "vad_duraklamali_kayit": int((df["duraklama_vad"] > 0).sum())}

    # --- hece dedektörü doğrulaması
    hata = (df["hece"] - df["ref_hece"]) / df["ref_hece"]
    dogrulama = {
        "rho_hece_ref": rho(df["hece"].to_numpy(float), df["ref_hece"].to_numpy(float)),
        "medyan_oran": float((df["hece"] / df["ref_hece"]).median()),
        "ortalama_mutlak_yuzde_hata": float(hata.abs().mean() * 100),
    }

    # --- bantlar
    bantlar = (df.groupby("bant")
                 .agg(n=("akicilik", "size"),
                      medyan_hece_hizi=("hece_hizi_dk", "median"),
                      duraklamali_oran=("duraklama_vad", lambda s: (s > 0).mean() * 100))
                 .reindex(["3–5", "6–7", "8–10"]))

    # --- kaydet
    df.to_csv(cikti / "kayitlar.csv", index=False)
    tablo.to_csv(cikti / "korelasyonlar.csv", index=False)
    grafikler(df, cikti)
    ozet = {
        "kayit": len(df), "konusmaci": int(df["konusmaci"].nunique()),
        "isleme_suresi_sn": round(sure, 1),
        "kayit_basina_ms": round(sure / len(df) * 1000, 1),
        "vad": args.vad, "ayarlar": vars(ay),
        "korelasyonlar": tablo.to_dict("records"),
        "whisper_karsilastirma": fark, "hece_dogrulama": dogrulama,
        "metin_ozet": metin_ozet,
        "sure_ms_kayit": {"akustik": float(df["sure_akustik_sn"].mean() * 1000),
                          "whisper": (float(df["sure_whisper_sn"].mean() * 1000)
                                      if "sure_whisper_sn" in df else None)},
        "bantlar": bantlar.reset_index().to_dict("records"),
    }
    (cikti / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2,
                                                default=float))

    sat = ["# Deney 1b: Akustik akıcılık ölçümü — sonuçlar", "",
           f"{len(df)} kayıt, {df['konusmaci'].nunique()} konuşmacı · "
           f"işleme {sure:.0f} sn ({sure / len(df) * 1000:.0f} ms/kayıt) · VAD: {args.vad}", "",
           "| Ölçüt | Spearman ρ | Konuşmacı bazlı %95 GA | n |", "|---|---|---|---|"]
    for _, r in tablo.iterrows():
        sat.append(f"| {r['ad']} | {r['rho']:.2f} | {r['ga_alt']:.2f} – {r['ga_ust']:.2f} | {r['n']} |")
    if fark:
        sat += ["", f"**Akustik hece hızı ile Whisper kelime hızı (aynı kayıtlar):** |ρ| farkı "
                f"{fark['fark']:+.3f} (%95 GA {fark['ga'][0]:+.3f} – {fark['ga'][1]:+.3f}); "
                f"iki hız ölçümü arasındaki ρ = {fark['iki_hiz_arasi_rho']:.2f}"]
    if metin_ozet:
        sat += ["", f"**Metin tarafı:** ortalama kelime hata oranı "
                f"%{metin_ozet['ortalama_kelime_hata_orani'] * 100:.1f}; dolgu kelime içeren kayıt "
                f"{metin_ozet['dolgu_iceren_kayit']}; en az bir duraklama: Whisper "
                f"{metin_ozet['whisper_duraklamali_kayit']}, VAD {metin_ozet['vad_duraklamali_kayit']} kayıt"]
    sat += ["", f"**Hece dedektörü doğrulaması:** referans cümle hecesiyle ρ = "
            f"{dogrulama['rho_hece_ref']:.2f}, medyan oran {dogrulama['medyan_oran']:.2f}, "
            f"ortalama mutlak hata %{dogrulama['ortalama_mutlak_yuzde_hata']:.0f}", "",
            "| Akıcılık bandı | n | Medyan hece hızı (hece/dk) | En az bir duraklama (%) |",
            "|---|---|---|---|"]
    for b, r in bantlar.iterrows():
        sat.append(f"| {b} | {r['n']:.0f} | {r['medyan_hece_hizi']:.0f} | {r['duraklamali_oran']:.0f} |")
    (cikti / "ozet.md").write_text("\n".join(sat) + "\n")
    print("\n" + "\n".join(sat))
    print(f"\nÇıktılar: {cikti.resolve()}")


if __name__ == "__main__":
    main()
