# Deney 2: Beceri açığı tespiti, anahtar kelime ile anlamsal eşleştirme

Başvurudaki Hedef 2: aday profili standart bir beceri taksonomisi üzerinden hedef rolün gereksinimleriyle eşleştirilecek. Eksik beceri tespitinde F1 ≥ 0,80'e ulaşılacak ve sonuç, anahtar kelime eşleştirmeyle karşılaştırılacak. Bu deney aynı karşılaştırmanın ilk sürümüdür. Dil modeliyle doğrulama adımı API anahtarı gerektirdiği için sonraki deneye bırakıldı.

## Veri

- **Rol gereksinimleri:** ESCO API'sinden 4 rolün zorunlu (essential) beceri ve bilgileri çekildi: yazılım geliştirici 23, web geliştirici 20, veri analisti 28, sistem yöneticisi 23 öğe. Her öğenin tercih edilen adı ve alternatif adları kullanıldı. Kod: `esco_cek.py`, çıktı: `veri/esco_roller.json`.
- **Sentetik CV'ler:** Rol başına 5 olmak üzere 20 İngilizce CV yazıldı (`veri/cvler.py`). Her rolün 1 CV'si geliştirme kümesine (yalnızca eşik seçimi), 4'ü test kümesine ayrıldı. Test kümesinde 376 gereksinim kararı var; bunların %65'i gerçekten eksik.
- **Etiketler:** CV yazılırken her gereksinim için kanıt olup olmadığı ve kanıtın nasıl ifade edildiği kaydedildi:
  - *açık:* ESCO adı ya da alternatif adlarından biri metinde geçiyor.
  - *eş anlamlı:* Farklı bir terim ya da somut araç adı kullanılmış (ör. "Git", "tools for software configuration management" için).
  - *dolaylı:* Beceri adı geçmiyor, yapılan iş anlatılıyor.

  Sözlükte olmayan gereksinim eksik sayılır. Test kümesindeki 133 var olan becerinin 32'si açık, 59'u eş anlamlı, 42'si dolaylı. Script, "açık" etiketli her becerinin adının metinde gerçekten geçtiğini, diğerlerinde geçmediğini kontrol eder; tutarsızlıkta çalışmayı durdurur.

## Yöntemler

| Kod | Yöntem |
|---|---|
| K0 | Kıyas: her gereksinimi eksik say |
| K1 | Anahtar kelime: ESCO tercih edilen adı CV'de geçiyor mu (kaba kök indirgemeyle) |
| K2 | Anahtar kelime + ESCO alternatif adları |
| A | Anlamsal: gereksinim adları ile CV cümleleri/listelenen öğeler arasındaki en yüksek kosinüs benzerliği ≥ eşik. Üç model: all-MiniLM-L6-v2, bge-small-en-v1.5, çok dilli paraphrase-MiniLM-L12-v2. Eşik geliştirme kümesinde makro F1'e göre seçildi. |
| H | Birleşik: K2 **veya** A |

## Sonuçlar (test kümesi)

Tam tablo: [`sonuclar/ozet.md`](sonuclar/ozet.md). Kayıt bazlı kararlar: `sonuclar/kararlar.csv`.

| Yöntem | Eksik F1 (Hedef 2) | Makro F1 (%95 GA) | Var olanı bulma | Eksiğe "var" deme |
|---|---|---|---|---|
| K0 Her şey eksik | 0,79 | 0,39 | %0 | %0 |
| K2 Anahtar kelime + alternatif adlar | 0,83 | 0,61 (0,54–0,67) | %24 | %0 |
| A Anlamsal (BGE) | 0,81 | 0,68 (0,63–0,72) | %45 | %12 |
| **H Birleşik (BGE + K2)** | 0,82 | **0,71 (0,66–0,75)** | %51 | %12 |

![Yöntemler](sonuclar/yontemler.png)

**1. Başvurudaki ölçüt bu veride ayırt edici değil.** Gereksinimlerin çoğu eksik olduğu için hiçbir şeye bakmadan "her şey eksik" diyen kıyas bile eksik F1'de 0,79 alıyor. Bu yüzden ek olarak iki ölçüt raporluyoruz: iki sınıfın F1 ortalaması olan makro F1 ve var olan becerileri bulma oranı. Adaya sahip olduğu bir beceriyi "eksik" demek kullanıcı açısından en kötü hata.

**2. Anahtar kelime yalnızca açık ifadeleri buluyor.** Alternatif adlarla bile eş anlamlı ve dolaylı ifadelerin hiçbirini bulamıyor; var olan becerilerin sadece %24'ünü yakalıyor.

**3. Birleşik yöntem en iyisi.** Makro F1'de anahtar kelimeye göre +0,10 (%95 GA 0,04–0,16) ve tek başına anlamsal yönteme göre +0,03 (0,01–0,05) daha iyi. Bedeli şu: gerçekten eksik becerilerin %12'sine "var" diyor.

**4. Belirsiz bölge dil modeli doğrulamasını gerektiriyor.** BGE skorları eşiğin ±0,05 yakınındaki kararlarda yalnızca %62 doğru, yazı turasına yakın. Eşikten uzak kararlarda eksik F1 0,89. Anahtar kelimenin bulamadığı kararların %40'ı bu bölgede. Bunları bir dil modeli kusursuz doğrulasaydı makro F1 en fazla 0,88'e çıkabilirdi (tavan). Bu, başvurudaki "eşik altında kalan belirsiz durumlar dil modeli tarafından doğrulanır" tasarımını destekliyor ve sonraki deneyin konusu.

**5. Model seçimi:** BGE ve MiniLM benzer (makro F1 0,68). Çok dilli model İngilizce CV'lerde belirgin şekilde zayıf (0,59). Türkçe CV'ler için ayrıca sınanmalı.

## Çalıştırma

```bash
cd experiments/deney2_beceri_acigi
pip install sentence-transformers      # torch ile birlikte
python esco_cek.py                     # isteğe bağlı: veri/esco_roller.json zaten repoda
python deney.py                        # yaklaşık 30 sn; modeller ilk seferde indirilir
```

## Sınırlılıklar

- CV'leri ve etiketleri aynı kişi (yapay zekâ asistanı) yazdı. Etiketler ekip tarafından gözden geçirilmeli; mümkünse ikinci bir etiketleyiciyle değerlendiriciler arası uyum ölçülmeli.
- Küçük örneklem: 16 test CV'si, 376 karar. Geliştirme kümesi 4 CV.
- Yalnızca İngilizce CV'ler; Türkçe ve karışık dilli CV'ler sınanmadı.
- ESCO gereksinimleri soyut ve bazen beklenmedik. Örneğin yazılım geliştirici için "technical drawings" ve "perform scientific research" zorunlu görünüyor. Gerçek iş ilanlarıyla karşılaştırma gerekli.
- Üç kategorili çıktı (Eşleşen / Zayıf / Eksik) henüz sınanmadı; bu deney var/eksik ayrımını ölçüyor.

## Kaynaklar

- ESCO (European Skills, Competences, Qualifications and Occupations), Avrupa Komisyonu: https://esco.ec.europa.eu, API: https://ec.europa.eu/esco/api
- Reimers, N. ve Gurevych, I. (2019). "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks", EMNLP 2019.
- Xiao, S. vd. (2023). "C-Pack: Packaged Resources To Advance General Chinese Embedding" (BGE modelleri), arXiv:2309.07597.
- Rosenberger, J. vd. (2025). "CareerBERT: Matching Resumes to ESCO Jobs in a Shared Embedding Space for Generic Job Recommendations", Expert Systems with Applications, 275, 127043.
