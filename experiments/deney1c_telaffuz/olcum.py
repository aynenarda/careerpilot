"""Deney 1c ölçüm adımı: Whisper kelime güveni + duraklama boşlukları.

Deney 1b ile birebir aynı 400 kaydı seçer (yetişkinler, tohum 42) ve her kayıt
için şunları sonuclar/olcumler.jsonl dosyasına yazar:
  - Whisper small.en çıktısı: kelimeler, kelime güvenleri (probability),
    segment avg_logprob, no_speech_prob
  - Okunan cümleyle kelime hizalaması ve hizalanan her kelime için
    (uzmanın kelime doğruluk puanı, Whisper güveni) çifti
  - Silero VAD konuşma bölgeleri arasındaki tüm boşluklar (sn)
  - Whisper kelime zaman damgaları arasındaki tüm boşluklar (sn)
İstatistikler analiz.py'dedir; ölçüm bir kez yapılır, analiz istenen kadar
tekrarlanabilir.

Çalıştırma (parça parça, kaldığı yerden devam eder):
  python olcum.py --zaman-siniri 150      # çıkış kodu 3 = devam edecek
"""

from __future__ import annotations

import argparse
import difflib
import io
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

KLASOR = Path(__file__).resolve().parent
D1B = KLASOR.parent / "deney1b_akustik"
sys.path.insert(0, str(D1B))
from akustik_olcutler import HEDEF_SR, mono_16k, silero_segmentleri  # noqa: E402

PARQUET = D1B / "veri/data/test-00000-of-00001.parquet"
DOLGU = {"um", "uh", "er", "erm", "ah", "eh", "hmm", "mm", "uhm", "hm"}


def kelimeler(metin: str) -> list:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", metin.lower())


def kayitlari_sec(n: int, tohum: int, min_yas: int) -> pd.DataFrame:
    """deney1b_akustik/deney_akustik.py ile aynı seçim: parquet sırası,
    yaş >= min_yas, reset_index, df.sample(n, random_state=tohum)."""
    df = pd.read_parquet(PARQUET)
    df["test_index"] = np.arange(len(df))
    df = df[df["age"] >= min_yas].reset_index(drop=True)
    return df.sample(n=min(n, len(df)), random_state=tohum)


def hizala(ref_kelimeler: list, ref_puan: list, hip: list):
    """Okunan cümle ile Whisper kelimelerini hizalar.

    hip: [(kelime, güven)]. Dönen liste: [(ref_kelime, uzman_puanı, güven,
    durum)] — durum 'esit' (aynı kelime), 'degisik' (1'e 1 farklı kelime)
    ya da 'eksik' (Whisper o kelimeyi hiç yazmadı; güven 0 sayılır).
    """
    sm = difflib.SequenceMatcher(a=ref_kelimeler, b=[h[0] for h in hip], autojunk=False)
    cikti = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            for i, j in zip(range(a0, a1), range(b0, b1)):
                cikti.append((ref_kelimeler[i], ref_puan[i], hip[j][1], "esit"))
        elif op == "replace" and (a1 - a0) == (b1 - b0):
            for i, j in zip(range(a0, a1), range(b0, b1)):
                cikti.append((ref_kelimeler[i], ref_puan[i], hip[j][1], "degisik"))
        elif op in ("replace", "delete"):
            # Eşit uzunlukta olmayan değişimde güvenleri ortalayıp paylaştır
            g = float(np.mean([h[1] for h in hip[b0:b1]])) if b1 > b0 else 0.0
            durum = "degisik" if b1 > b0 else "eksik"
            for i in range(a0, a1):
                cikti.append((ref_kelimeler[i], ref_puan[i], g, durum))
    return cikti


def wer(ref: list, hip: list) -> float:
    d = list(range(len(hip) + 1))
    for i in range(1, len(ref) + 1):
        onceki, d[0] = d[0], i
        for j in range(1, len(hip) + 1):
            gecici = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, onceki + (ref[i - 1] != hip[j - 1]))
            onceki = gecici
    return d[len(hip)] / max(1, len(ref))


_MODEL = None


def olc(r, args) -> dict:
    global _MODEL
    import soundfile as sf
    from faster_whisper import WhisperModel

    x, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), always_2d=False)
    x = mono_16k(x, sr).astype(np.float32)

    seg = silero_segmentleri(x, HEDEF_SR, args.vad_min_sessizlik_ms, args.vad_pad_ms)
    vad_bosluk = [round(seg[i + 1][0] - seg[i][1], 3) for i in range(len(seg) - 1)]
    span = (seg[-1][1] - seg[0][0]) if seg else float("nan")

    if _MODEL is None:
        _MODEL = WhisperModel("small.en", device="cpu", compute_type="int8")
    t0 = time.perf_counter()
    segs, _ = _MODEL.transcribe(x, language="en", word_timestamps=True, beam_size=5,
                                condition_on_previous_text=False)
    segs = list(segs)
    sure_whisper = time.perf_counter() - t0

    hip, damgalar = [], []
    for s in segs:
        for w in (s.words or []):
            for k in kelimeler(w.word):
                hip.append((k, float(w.probability)))
            if kelimeler(w.word):
                damgalar.append((w.start, w.end))
    wh_bosluk = [round(damgalar[i + 1][0] - damgalar[i][1], 3) for i in range(len(damgalar) - 1)]

    ref_k = [kelimeler(w["text"]) for w in r["words"]]
    ref_duz, ref_puan = [], []
    for kk, w in zip(ref_k, r["words"]):
        for k in kk:
            ref_duz.append(k)
            ref_puan.append(float(w["accuracy"]))
    cift = hizala(ref_duz, ref_puan, hip)
    guven = [p for _, p in hip]

    return {
        "test_index": int(r["test_index"]),
        "konusmaci": str(r["speaker"]),
        "yas": int(r["age"]),
        "metin": r["text"],
        "dogruluk": float(r["accuracy"]),
        "akicilik": float(r["fluency"]),
        "prozodi": float(r["prosodic"]),
        "toplam": float(r["total"]),
        "whisper_metin": " ".join(k for k, _ in hip),
        "kelime_guveni": guven,
        "avg_logprob": float(np.mean([s.avg_logprob for s in segs])) if segs else float("nan"),
        "no_speech_prob": float(np.mean([s.no_speech_prob for s in segs])) if segs else float("nan"),
        "wer": wer(ref_duz, [k for k, _ in hip]),
        "dolgu": sum(k in DOLGU for k, _ in hip),
        "hizali": [[a, b, round(c, 4), d] for a, b, c, d in cift],
        "vad_bosluk": vad_bosluk,
        "whisper_bosluk": wh_bosluk,
        "konusma_suresi_sn": span,
        "fonasyon_suresi_sn": sum(b - a for a, b in seg),
        "sure_whisper_sn": sure_whisper,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=400)
    p.add_argument("--tohum", type=int, default=42)
    p.add_argument("--min-yas", type=int, default=18)
    p.add_argument("--vad-min-sessizlik-ms", type=int, default=100)
    p.add_argument("--vad-pad-ms", type=int, default=30)
    p.add_argument("--cikti", default=str(KLASOR / "sonuclar/olcumler.jsonl"))
    p.add_argument("--zaman-siniri", type=float, default=0)
    args = p.parse_args()

    df = kayitlari_sec(args.n, args.tohum, args.min_yas)
    d1b = D1B / "sonuclar/kayitlar.csv"
    if d1b.exists():
        ayni = set(pd.read_csv(d1b)["test_index"]) == set(df["test_index"])
        print(f"Deney 1b ile aynı kayıtlar: {'EVET' if ayni else 'HAYIR'}")
        if not ayni:
            raise SystemExit("Kayıt seçimi Deney 1b ile uyuşmuyor; durduruldu.")
    print(f"{len(df)} kayıt, {df['speaker'].nunique()} konuşmacı")

    yol = Path(args.cikti)
    yol.parent.mkdir(parents=True, exist_ok=True)
    biten = set()
    if yol.exists():
        biten = {json.loads(s)["test_index"] for s in yol.read_text().splitlines() if s.strip()}
    t0 = time.time()
    for r in df.to_dict("records"):
        if int(r["test_index"]) in biten:
            continue
        d = olc(r, args)
        with yol.open("a") as f:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
        biten.add(d["test_index"])
        if len(biten) % 25 == 0:
            print(f"  {len(biten)}/{len(df)} ({time.time() - t0:.0f} sn)", flush=True)
        if args.zaman_siniri and time.time() - t0 > args.zaman_siniri:
            print(f"DEVAM: {len(biten)}/{len(df)}")
            raise SystemExit(3)
    print(f"TAMAM: {len(biten)}/{len(df)}")


if __name__ == "__main__":
    main()
