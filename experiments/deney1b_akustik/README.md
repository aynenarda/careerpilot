# Deney 1b: Konuşma akıcılığı, metinden mi sesten mi?

Deney 1'de konuşma hızı, Whisper'ın ürettiği metindeki kelime sayısından hesaplanmıştı. Danışmanımız zamanlama ölçütlerinin doğrudan sesten de çıkarılabileceğini sordu. Bu deney iki yolu **aynı kayıtlarda, aynı duraklama tanımıyla ve aynı istatistikle** karşılaştırır.

| | Metin yolu (Deney 1'in yöntemi) | Ses yolu (akustik) |
|---|---|---|
| Konuşma hızı | Whisper small.en kelime sayısı ÷ konuşma süresi (kelime/dk) | Sesteki hece çekirdeği sayısı ÷ konuşma süresi (hece/dk) |
| Duraklama | Whisper kelime zaman damgaları arasındaki ≥ 0,3 sn boşluklar | Silero VAD ile ≥ 0,3 sn sessizlikler; ek olarak modelsiz yoğunluk eşiği |
| Ortak | speechocean762 test bölümü, yetişkinler, tohum 42 ile 400 kayıt (61 konuşmacı, 19–43 yaş); konuşma süresi Silero VAD'den; Spearman ρ, konuşmacı bazlı bootstrap %95 güven aralığı | |

## Sonuçlar

Uzman akıcılık puanıyla Spearman ρ. Duraklama ölçütleri beklendiği gibi negatif ilişkili. Tam tablo: [`sonuclar/ozet.md`](sonuclar/ozet.md).

| Ölçüt | Metin | Ses |
|---|---|---|
| Konuşma hızı | **0,69** (0,54–0,79) | 0,51 (0,35–0,65) |
| Duraklama sayısı | −0,18 (Whisper zaman damgası) | **−0,56** (Silero VAD), −0,55 (modelsiz eşik) |
| Birleşik skor: z(hız) − z(duraklama) | **0,68** | 0,54 |
| Kayıt başına işlem süresi | 1.661 ms | **13 ms** |

- **Duraklama sesten ölçülmeli.** VAD ve hiç model kullanmayan yoğunluk eşiği aynı sonucu veriyor; Whisper sessizliği komşu kelimelerin süresine katıyor.
- **Hızda metin yolu anlamlı ölçüde daha iyi.** |ρ| farkı 0,18, %95 GA 0,08–0,28. Sorun hece biriminde değil, dedektörün sayım hatasında: okunan cümlenin gerçek hece sayısıyla ρ = 0,75. Cümleler kısa (medyan 8 hece, 2,6 sn) ve dedektörün hatasının standart sapması 2,4 hece (referansla ρ = 0,72).
- **Karar: hibrit ölçüm.** Duraklama sesten (VAD), hız şimdilik metinden. Whisper sistemde zaten kalıyor, çünkü içerik değerlendirmesi ve CEFR tahmini metne dayanıyor.
- **Deney 1 yeniden üretildi:** Whisper hızı ρ 0,69 (Deney 1: 0,68), VAD duraklaması −0,56 (−0,57), kelime hata oranı %20,3 (%19,8).

## Yöntem: hece çekirdeği tespiti

de Jong ve Wempe (2009) Praat scriptinin yaklaşımı numpy/scipy ile yeniden uygulandı; Praat veya parselmouth gerekmez.

1. 64 ms pencere ve 10 ms adımla yoğunluk eğrisi (dB) çıkarılır.
2. Sessizlik eşiği, yoğunluğun %99'luk değerinin 25 dB altıdır.
3. Eşiğin üstündeki yerel tepeler aday hecedir.
4. İki tepe arasındaki çukur 2 dB'den sığsa ikisi tek hece sayılır.
5. Tepe anında ses perdeli değilse (normalize öz-ilinti < 0,45) elenir.
6. Yalnızca VAD'nin konuşma dediği bölgelerdeki tepeler sayılır.

Parametreler yöntemin yayımlanmış varsayılanlarıdır ve sonuçlara bakılmadan sabitlendi.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `akustik_olcutler.py` | Sinyal işleme: yoğunluk, hece çekirdekleri, duraklamalar |
| `deney_akustik.py` | Veri yükleme, iki yolun ölçümü, istatistik, grafikler |
| `test_sentetik.py` | Hece ve duraklama sayısı bilinen sentetik seslerle birim testi |
| `calistir.py` | Tek komutla kurulum ve çalıştırma (sanal ortam, paketler, test, deney) |
| `sonuclar/` | Bu çalıştırmanın çıktıları: `ozet.md`, `ozet.json`, `korelasyonlar.csv`, `kayitlar.csv` (kayıt bazlı tüm ölçümler) ve grafikler |

## Çalıştırma

Gerekenler: Python 3.9+, `numpy scipy pandas soundfile matplotlib faster-whisper datasets`.

```bash
cd experiments/deney1b_akustik
python test_sentetik.py                  # "Tüm testler geçti." görmelisiniz
python deney_akustik.py --whisper        # iki yol birlikte, aynı kayıtlarda
```

Ya da her şeyi tek seferde kurup çalıştırmak için: `python calistir.py`.

- **Veri:** `veri/data/test-00000-of-00001.parquet` varsa oradan okunur, yoksa Hugging Face'ten indirilir (311 MB). `veri/` git'e girmez. Elle indirmek için:
  `huggingface-cli download mispeech/speechocean762 data/test-00000-of-00001.parquet --repo-type dataset --local-dir veri`
- **Süre:** Whisper kayıt başına yaklaşık 1,7 sn (4 çekirdekli işlemci), 400 kayıt yaklaşık 11 dakika. Akustik yol tek başına birkaç saniye sürer (`--whisper` olmadan).
- **Parça parça çalıştırma:** `--onbellek sonuclar/onbellek.jsonl --zaman-siniri 150` ile her çalıştırma 150 saniye sonra kaydedip çıkar (çıkış kodu 3); aynı komut tekrarlandıkça kaldığı yerden devam eder. Son çalıştırma istatistikleri üretir.
- **Deney 1 ile birebir aynı kayıtlar:** Deney 1'in kayıt bazlı CSV'si `--deney1-csv <dosya> --id-sutunu <sütun> --hiz-sutunu <sütun>` ile verilirse o kayıtlar kullanılır. Bu çalıştırmada CSV olmadığından aynı seçim kuralı kullanıldı; kayıt, konuşmacı sayısı ve yaş aralığı tutuyor, ancak kayıt listeleri birebir karşılaştırılmadı.
- **VAD ayarları:** `--vad-min-sessizlik-ms 100 --vad-pad-ms 30` varsayılan. faster-whisper'ın kendi varsayılanları (2000 ms, 400 ms) kısa duraklamaları yutar.

## Sınırlılıklar

- Okunan kısa cümleler: birkaç hecelik sayım hatası görece büyük. Serbest konuşmada (Speak & Improve 2025) tekrarlanmalı.
- Tek dil grubu (anadili Mandarin Çincesi), yalnızca yetişkinler.
- Dolgu kelime oranı ölçülemedi: Whisper 400 kaydın yalnızca birinde dolgu yazdı.

## Kaynaklar

- de Jong, N. H. ve Wempe, T. (2009). "Praat script to detect syllable nuclei and measure speech rate automatically", *Behavior Research Methods*, 41(2), 385–390. https://doi.org/10.3758/BRM.41.2.385
- Zhang, J. vd. (2021). "speechocean762: An Open-Source Non-Native English Speech Corpus for Pronunciation Assessment", Interspeech 2021, 3710–3714. https://doi.org/10.21437/Interspeech.2021-1259
- Radford, A. vd. (2022). "Robust Speech Recognition via Large-Scale Weak Supervision", arXiv:2212.04356.
- Silero VAD: https://github.com/snakers4/silero-vad · faster-whisper 1.2.1: https://github.com/SYSTRAN/faster-whisper
