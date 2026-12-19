"""Deney 1e hazırlık: sesleri çöz, VAD bölgelerini ve referans hece sayılarını önbelleğe al.

- Eğitim: speechocean762 train bölümünün yetişkinlerinden 500 kayıt (tohum 0).
  Test kümesiyle ortak konuşmacı yok.
- Test: Deney 1b/1c/1d ile aynı 400 kayıt.
Referans hece sayısı: okunan cümlenin CMU telaffuz sözlüğündeki hece (ünlü) sayısı;
sözlükte olmayan kelimede kaba kural (Deney 1b'deki).
Çıktı: onbellek/{egitim,test}.pkl  (git'e girmez)
"""

from __future__ import annotations

import io
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KLASOR = Path(__file__).resolve().parent
D1B = KLASOR.parent / "deney1b_akustik"
sys.path.insert(0, str(D1B))
sys.path.insert(0, str(KLASOR.parent / "deney1c_telaffuz"))
from akustik_olcutler import HEDEF_SR, ingilizce_hece_tahmini, mono_16k, silero_segmentleri  # noqa: E402
from olcum import kayitlari_sec  # noqa: E402


def hece_sayaci():
    import cmudict
    sozluk = cmudict.dict()

    def say(metin):
        toplam, bulunan, kelime = 0, 0, 0
        for k in re.findall(r"[a-z']+", metin.lower()):
            kelime += 1
            if k in sozluk:
                toplam += sum(ch[-1].isdigit() for ch in sozluk[k][0])
                bulunan += 1
            else:
                toplam += ingilizce_hece_tahmini(k)
        return toplam, bulunan, kelime
    return say


def isle(df, say):
    import soundfile as sf
    kayitlar = []
    for r in df.to_dict("records"):
        x, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), always_2d=False)
        x = mono_16k(x, sr).astype(np.float32)
        seg = silero_segmentleri(x, HEDEF_SR, 100, 30)
        hece, bulunan, kelime = say(r["text"])
        kayitlar.append({"test_index": int(r.get("test_index", -1)), "konusmaci": str(r["speaker"]),
                         "metin": r["text"], "akicilik": float(r["fluency"]), "ses": x, "seg": seg,
                         "ref_hece": hece, "ref_kelime": kelime, "sozlukte": bulunan})
    return kayitlar


def main():
    say = hece_sayaci()
    (KLASOR / "onbellek").mkdir(exist_ok=True)
    tr = pd.read_parquet(D1B / "veri/data/train-00000-of-00001.parquet")
    tr = tr[tr["age"] >= 18].sample(n=500, random_state=0)
    te = kayitlari_sec(400, 42, 18)
    assert not set(tr["speaker"]) & set(te["speaker"]), "eğitim ve testte ortak konuşmacı var"
    for ad, df in (("egitim", tr), ("test", te)):
        k = isle(df, say)
        with open(KLASOR / "onbellek" / f"{ad}.pkl", "wb") as f:
            pickle.dump(k, f)
        kapsama = sum(r["sozlukte"] for r in k) / sum(r["ref_kelime"] for r in k)
        print(f"{ad}: {len(k)} kayıt, {len({r['konusmaci'] for r in k})} konuşmacı, "
              f"CMU sözlüğü kelime kapsaması %{kapsama * 100:.1f}")


if __name__ == "__main__":
    main()
