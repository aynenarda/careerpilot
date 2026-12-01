# Deney 1b: Metne dönüştürmeden akıcılık ölçümü

Deney 1'de konuşma hızı, Whisper'ın ürettiği metindeki kelime sayısından hesaplanıyordu. Bu deneyde metne dönüştürme hiç kullanılmıyor ve bütün ölçütler doğrudan sesten çıkarılıyor. Deney 1'den tek fark bu; veri, duraklama tanımı ve istatistik aynı.

| | Deney 1 | Deney 1b (bu) |
|---|---|---|
| Konuşma hızı | Whisper kelime sayısı ÷ süre (kelime/dk) | Sesteki hece çekirdeği sayısı ÷ süre (hece/dk) |
| Duraklama | Silero VAD, ≥ 0,3 sn | Aynı. Ek olarak tamamen modelsiz yoğunluk eşiği |
| Yeni ölçütler | — | Artikülasyon hızı, ortalama akış uzunluğu, fonasyon oranı, toplam duraklama süresi |
| Veri ve istatistik | speechocean762 test, yetişkin, 400 kayıt, tohum 42; Spearman ρ, konuşmacı bazlı %95 GA | Aynı |

## Yöntem

Hece çekirdeği tespiti, de Jong & Wempe (2009) Praat scriptinin yaklaşımını numpy/scipy ile yeniden uyguluyor. Praat ya da parselmouth kurmanız gerekmiyor.

1. 64 ms pencere ve 10 ms adımla yoğunluk eğrisi (dB) çıkarılır.
2. Sessizlik eşiği, yoğunluğun %99'luk değerinin 25 dB altıdır.
3. Eşiğin üstündeki yerel tepeler aday hecedir.
4. İki tepe arasındaki çukur 2 dB'den sığsa ikisi tek hece sayılır.
5. Tepe anında ses perdeli (sesli) değilse, örneğin "s" sesi ya da gürültüyse, tepe elenir. Ölçüt, normalize öz-ilinti ≥ 0,45'tir.
6. Yalnızca VAD'nin konuşma dediği bölgelerdeki tepeler sayılır.

Parametreler (−25 dB, 2 dB, 0,3 sn) yöntemin yayımlanmış varsayılanlarıdır ve sonuçlara bakılmadan sabitlendi.

## Çalıştırma

Deney 1 için kurduğunuz ortam yeterli: `numpy scipy pandas soundfile matplotlib faster-whisper datasets`.

```bash
cd experiments/deney1b_akustik
python test_sentetik.py          # birkaç saniye; "Tüm testler geçti." görmelisiniz

# Önerilen: Deney 1'in kayıt bazlı CSV'si ile birebir aynı kayıtlar
python deney_akustik.py \
  --deney1-csv ../deney1_akicilik/<sonuç dosyası>.csv \
  --id-sutunu <kayıt kimliği sütunu> \
  --hiz-sutunu <Whisper kelime/dk sütunu> \
  --vad-min-sessizlik-ms <Deney 1'deki değer> --vad-pad-ms <Deney 1'deki değer>

# CSV yoksa: aynı seçim kuralıyla yeniden örnekler (birebir aynı kayıtlar olmayabilir)
python deney_akustik.py
```

**Önemli:** Duraklama sayıları Deney 1 ile aynı çıksın diye `--vad-min-sessizlik-ms` ve `--vad-pad-ms` değerlerini Deney 1'de `VadOptions`'a verdiğiniz değerlerle aynı yapın. Varsayılanlar 100 ms ve 30 ms. faster-whisper'ın kendi varsayılanları (2000 ms ve 400 ms) kısa duraklamaları yutar.

Kimlik sütunu dosya adı (`000010011`, `.../000010011.WAV`) ya da test bölümündeki sıra numarası olabilir; script hangisi olduğunu kendisi bulur. Kayıt başına yalnızca birkaç milisaniye işlem yapılıyor, en uzun adım VAD. 400 kayıt birkaç dakikada biter; Deney 1'de bu 26 dakika sürmüştü.

## Çıktılar (`sonuclar/`)

| Dosya | İçerik |
|---|---|
| `ozet.md` | Sunuma hazır tablolar: korelasyonlar, Whisper ile fark, hece doğrulaması, bantlar |
| `korelasyonlar.csv` | Her ölçüt için ρ ve konuşmacı bazlı %95 GA |
| `kayitlar.csv` | Kayıt bazlı tüm ölçümler |
| `ozet.json` | Tüm sayılar ve ayarlar |
| `hece_hizi_vs_akicilik.png` | Hece hızı ve uzman puanı |
| `hece_dogrulama.png` | Bulunan hece ile referans cümledeki hece |
| `whisper_vs_akustik.png` | İki hız ölçümü aynı kayıtlarda (CSV verildiyse) |

## Nasıl okunmalı

- **Ana karşılaştırma:** "Hece hızı (akustik)" ile "Deney 1: Whisper kelime hızı" satırlarının ρ değerleri. Altındaki "|ρ| farkı" satırı, farkın %95 güven aralığını verir. Aralık 0'ı içeriyorsa iki yöntem istatistiksel olarak ayırt edilemiyor demektir. Bu durumda da akustik yöntem metne dönüştürme gerektirmediği, aksan kaynaklı tanıma hatasından etkilenmediği ve çok daha hızlı olduğu için tercih sebebidir.
- **Referans: doğru metinden kelime hızı:** Whisper'ın yerine okunan cümlenin kendisi kullanılır. Bu, metin tabanlı yöntemin tanıma hatası olmasaydı ulaşabileceği tavandır. Whisper ile bu satır arasındaki fark, %19,8'lik kelime hata oranının bedelini gösterir. Gerçek mülakatta doğru metin bilinmez; bu satır yalnızca kıyas içindir.
- **Hece dedektörü doğrulaması:** Referans cümlenin hecesi basit bir kuralla tahmin ediliyor, yani kaba bir ölçüm. Bakılacak şey ρ'nun yüksek olması. Medyan oran 1'den biraz sapabilir; de Jong & Wempe yöntemi bitişik heceleri birleştirdiği için heceleri hafifçe eksik saymaya eğilimlidir.
- **Artikülasyon hızı** duraklamalar çıkarıldıktan sonraki hızdır. Uzman puanıyla ilişkisi zayıf çıkarsa bu beklenen bir sonuç: puanı belirleyen asıl şey duraklamalar.

## Sınırlılıklar

- Dolgu sesleri ("ıı", "um") bu sürümde ayrıca sayılmıyor. Deney 1'de de Whisper hiçbirini yazmamıştı. Serbest konuşma verisinde (Speak & Improve) ayrıca ele alınmalı.
- Okuma verisi, tek dil grubu ve kısa cümleler: Deney 1'deki sınırlılıklar aynen geçerli.

## Kaynak

de Jong, N. H. ve Wempe, T. (2009). "Praat script to detect syllable nuclei and measure speech rate automatically", *Behavior Research Methods*, 41(2), 385–390. https://doi.org/10.3758/BRM.41.2.385
