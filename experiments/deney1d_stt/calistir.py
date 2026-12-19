"""Deney 1d: konuşmadan metne (Whisper) model boyutlarının karşılaştırması.

Deney 1b/1c ile aynı 400 kaydı (speechocean762 test, yetişkinler, tohum 42)
seçilen Whisper modeliyle metne çevirir ve kayıt başına şunları
sonuclar/<model>.jsonl dosyasına yazar: metin, kelime sayısı, kelime hata
oranı, kelime güvenleri, işlem süresi. Konuşma süresi ve duraklamalar her
modelde aynı Silero VAD'den gelir; yalnızca metne dönüştürme değişir.

Parça parça çalışır; kaldığı yerden devam eder:
  python calistir.py --model tiny.en
  python calistir.py --model medium.en --zaman-siniri 150   # çıkış kodu 3 = devam
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import time
from pathlib import Path

import numpy as np

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent / "deney1c_telaffuz"))
from olcum import kayitlari_sec, kelimeler, wer  # noqa: E402
from akustik_olcutler import HEDEF_SR, mono_16k, silero_segmentleri  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--n", type=int, default=400)
    p.add_argument("--zaman-siniri", type=float, default=0)
    p.add_argument("--cekirdek", type=int, default=0, help="CPU iş parçacığı sayısı (0 = varsayılan)")
    args = p.parse_args()

    import soundfile as sf
    from faster_whisper import WhisperModel

    df = kayitlari_sec(400, 42, 18).head(args.n)
    yol = KLASOR / "sonuclar" / f"{args.model}.jsonl"
    yol.parent.mkdir(parents=True, exist_ok=True)
    biten = set()
    if yol.exists():
        biten = {json.loads(s)["test_index"] for s in yol.read_text().splitlines() if s.strip()}

    t_yukle = time.perf_counter()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=args.cekirdek)
    print(f"{args.model} yüklendi ({time.perf_counter() - t_yukle:.1f} sn); {len(biten)}/{len(df)} kayıt hazır")

    t0 = time.time()
    for r in df.to_dict("records"):
        if int(r["test_index"]) in biten:
            continue
        x, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), always_2d=False)
        x = mono_16k(x, sr).astype(np.float32)
        sure_ses = len(x) / HEDEF_SR
        seg = silero_segmentleri(x, HEDEF_SR, 100, 30)
        span = (seg[-1][1] - seg[0][0]) if seg else float("nan")

        t1 = time.perf_counter()
        segs, _ = model.transcribe(x, language="en", word_timestamps=True, beam_size=5,
                                   condition_on_previous_text=False)
        segs = list(segs)
        sure = time.perf_counter() - t1

        hip, guven = [], []
        for s in segs:
            for w in (s.words or []):
                for k in kelimeler(w.word):
                    hip.append(k)
                    guven.append(float(w.probability))
        ref = [k for w in r["words"] for k in kelimeler(w["text"])]
        d = {"test_index": int(r["test_index"]), "konusmaci": str(r["speaker"]),
             "dogruluk": float(r["accuracy"]), "akicilik": float(r["fluency"]),
             "metin": " ".join(hip), "kelime": len(hip), "wer": wer(ref, hip),
             "ort_guven": float(np.mean(guven)) if guven else float("nan"),
             "konusma_suresi_sn": span, "ses_suresi_sn": sure_ses, "sure_sn": sure}
        with yol.open("a") as f:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
        biten.add(d["test_index"])
        if len(biten) % 50 == 0:
            print(f"  {len(biten)}/{len(df)} ({time.time() - t0:.0f} sn)", flush=True)
        if args.zaman_siniri and time.time() - t0 > args.zaman_siniri:
            print(f"DEVAM: {len(biten)}/{len(df)}")
            raise SystemExit(3)
    print(f"TAMAM: {args.model} {len(biten)}/{len(df)}")


if __name__ == "__main__":
    main()
