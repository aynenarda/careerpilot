"""Tek tıkla Deney 1b: ortamı kurar, veriyi indirir, iki yöntemi de çalıştırır.

VS Code'da açıp "Run Python File" ile ya da `python3 calistir.py` ile çalıştırın.
- Bu klasörde .venv sanal ortamını kurar (ilk seferde birkaç dakika).
- Paketler: numpy scipy pandas soundfile matplotlib faster-whisper datasets
- speechocean762 test bölümünü Hugging Face'ten indirir (~311 MB, önbelleğe alınır).
- Önce sentetik testleri, sonra deneyi (metin + akustik) çalıştırır.
- Tüm çıktı sonuclar/calisma.log dosyasına da yazılır; durum sonuclar/DURUM.txt'de.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
VENV = KLASOR / ".venv"
SONUC = KLASOR / "sonuclar"
LOG = SONUC / "calisma.log"
DURUM = SONUC / "DURUM.txt"
PAKETLER = ["numpy", "scipy", "pandas", "soundfile", "matplotlib",
            "faster-whisper", "datasets"]


def durum(metin):
    DURUM.write_text(time.strftime("%H:%M:%S ") + metin + "\n")
    yaz(f"=== {metin}")


def yaz(satir):
    print(satir, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(satir + "\n")


def calistir(komut):
    yaz("$ " + " ".join(str(k) for k in komut))
    p = subprocess.Popen([str(k) for k in komut], cwd=KLASOR, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, bufsize=1,
                         env={**os.environ, "PYTHONUNBUFFERED": "1",
                              "HF_HUB_DISABLE_PROGRESS_BARS": "1",
                              "TOKENIZERS_PARALLELISM": "false"})
    for satir in p.stdout:
        yaz(satir.rstrip())
    p.wait()
    if p.returncode != 0:
        durum(f"HATA (çıkış kodu {p.returncode}): {' '.join(str(k) for k in komut[1:3])}")
        sys.exit(p.returncode)


def main():
    SONUC.mkdir(exist_ok=True)
    LOG.write_text("")
    yaz(f"Python: {sys.executable} ({sys.version.split()[0]})")
    if sys.version_info < (3, 9):
        durum("HATA: Python 3.9 veya üstü gerekli")
        sys.exit(1)

    py = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not py.exists():
        durum("Sanal ortam kuruluyor")
        calistir([sys.executable, "-m", "venv", VENV])
    durum("Paketler kuruluyor")
    calistir([py, "-m", "pip", "install", "-q", "--upgrade", "pip"])
    calistir([py, "-m", "pip", "install", "-q", *PAKETLER])

    durum("Sentetik testler")
    calistir([py, "test_sentetik.py"])

    durum("Deney çalışıyor (veri indirme + Whisper + akustik)")
    baslangic = time.time()
    calistir([py, "deney_akustik.py", "--whisper", *sys.argv[1:]])
    durum(f"BİTTİ ({(time.time() - baslangic) / 60:.1f} dk). Sonuçlar: sonuclar/ozet.md")


if __name__ == "__main__":
    main()
