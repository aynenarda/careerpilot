"""ESCO API'sinden hedef rollerin zorunlu beceri ve bilgilerini çeker.

Çıktı: veri/esco_roller.json — her rol için zorunlu (essential) beceri/bilgi
listesi; her öğenin tercih edilen adı, alternatif adları ve açıklaması.
Kaynak: https://ec.europa.eu/esco/api (ESCO, Avrupa Komisyonu, açık lisans).
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://ec.europa.eu/esco/api"
ROLLER = {"software developer": "Yazılım geliştirici",
          "web developer": "Web geliştirici",
          "data analyst": "Veri analisti",
          "ICT system administrator": "Sistem yöneticisi"}


def al(yol, **p):
    url = f"{API}/{yol}?{urllib.parse.urlencode(p)}"
    for deneme in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 * (deneme + 1))
    raise RuntimeError(url)


def main():
    cikti = {}
    for ad, tr in ROLLER.items():
        sonuc = al("search", text=ad, type="occupation", language="en", limit=1)["_embedded"]["results"][0]
        assert sonuc["title"] == ad, sonuc["title"]
        meslek = al("resource/occupation", uri=sonuc["uri"], language="en")
        ogeler = []
        for bag in meslek["_links"].get("hasEssentialSkill", []):
            b = al("resource/skill", uri=bag["uri"], language="en")
            ogeler.append({
                "uri": b["uri"],
                "ad": b["preferredLabel"]["en"],
                "alternatif": b.get("alternativeLabel", {}).get("en", []),
                "aciklama": (b.get("description", {}).get("en", {}) or {}).get("literal", ""),
                "tur": "bilgi" if "knowledge" in json.dumps(b.get("_links", {}).get("hasSkillType", "")) else "beceri",
            })
        cikti[ad] = {"tr": tr, "uri": sonuc["uri"], "zorunlu": ogeler}
        print(f"{ad}: {len(ogeler)} zorunlu öğe")
    Path("veri/esco_roller.json").write_text(json.dumps(cikti, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
