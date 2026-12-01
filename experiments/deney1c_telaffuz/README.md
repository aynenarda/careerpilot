# Deney 1c: Telaffuz ölçümü ve duraklama eşiği duyarlılığı

İki soru, Deney 1b ile aynı 400 kayıtta (speechocean762 test, yetişkinler, tohum 42; 61 konuşmacı):

1. **Telaffuz:** Whisper'ın kelime güveni (probability), uzmanların telaffuz doğruluk puanıyla ne kadar uyumlu? Başvurudaki ölçüt: akıcılık ve telaffuz skorlarında Spearman ρ ≥ 0,60.
2. **Eşik:** Deney 1 ve 1b'de önceden seçilen 0,3 sn duraklama eşiği sonucu ne kadar etkiliyor?

## Sonuçlar

Tam tablolar: [`sonuclar/ozet.md`](sonuclar/ozet.md).

**Cümle düzeyi.** Ortalama kelime güveni ile uzman doğruluk puanı: **ρ = 0,67** (%95 GA 0,57–0,74). Bu değer 0,60 hedefinin üzerinde ve okunan metni bilmeyi gerektirmiyor. Okunan metinle hesaplanan kelime doğruluğu (−WER) daha zayıf: 0,58.

**Önemli uyarı.** Bu veri setinde uzmanların doğruluk ve akıcılık puanları birbiriyle çok ilişkili (ρ = 0,88). Ortalama güven akıcılıkla da ρ = 0,66 veriyor. Kısmi korelasyonlar, iki ölçütün yine de kendi boyutunu izlediğini gösteriyor:

- Kelime güveni ile doğruluk, akıcılık sabitken: 0,25 (0,16–0,34)
- VAD duraklama sayısı ile akıcılık, doğruluk sabitken: −0,32 (−0,41 ile −0,24)

**Kelime düzeyi.** 2.840 kelimenin 289'u uzmanca hatalı sayıldı (kelime puanı < 7).

- Kelime güveni hatalı kelimeyi **AUC = 0,81** (0,78–0,84) ile ayırt ediyor. Ortalama güven hatalı kelimelerde 0,58, doğru kelimelerde 0,86.
- Kesinlik düşük: güveni 0,5'in altındaki kelimelerin yalnızca %35'i gerçekten hatalı. Bu yüzden geri bildirimde "bu kelimeyi kontrol et" gibi yumuşak bir dil kullanılmalı.

**Duraklama eşiği.**

- VAD ile ρ, 0,15–0,4 sn arasında neredeyse sabit (−0,58 ile −0,52 arası, güven aralıkları örtüşüyor). 0,5 sn'den sonra düşüyor (1,0 sn'de −0,29). 0,3 sn makul bir seçim ve sonuç bu aralıkta eşiğe duyarlı değil.
- Whisper zaman damgaları kısa eşiklerde VAD'nin çok gerisinde (en iyi değeri −0,29; VAD'nin en iyisi −0,59). 0,75 sn ve üstünde VAD de düştüğü için ikisi yakınlaşıyor ve güven aralıkları örtüşüyor.

## Dosyalar ve çalıştırma

| Dosya | İçerik |
|---|---|
| `olcum.py` | Whisper small.en (kelime güveni, zaman damgaları) ve Silero VAD boşluklarını ölçer, `sonuclar/olcumler.jsonl`'a yazar. Deney 1b'nin kayıtlarıyla aynı olduğunu kontrol eder. |
| `analiz.py` | Ses işlemeden tüm istatistikleri ve grafikleri üretir (saniyeler). |

```bash
cd experiments/deney1c_telaffuz
python olcum.py --zaman-siniri 150   # çıkış kodu 3: tekrar çalıştırın, kaldığı yerden devam eder
python analiz.py
```

Veri, `../deney1b_akustik/veri/` altındaki parquet dosyasından okunur (bkz. Deney 1b README). Gerekenler Deney 1b ile aynı. Whisper kayıt başına yaklaşık 1,6 sn sürer; 400 kayıt yaklaşık 11 dakika.

**Kelime hizalaması:** Okunan cümle ile Whisper metni `difflib` ile hizalanır. Birebir eşleşen ve 1'e 1 değişen kelimeler kendi güvenini alır. Eşit uzunlukta olmayan değişimlerde güvenlerin ortalaması kullanılır. Whisper'ın hiç yazmadığı kelimelerin güveni 0 sayılır.

## Sınırlılıklar

- Okuma verisi; serbest konuşmada güven, kelime seçimi ve dilbilgisi hatalarından da etkilenir.
- Tek dil grubu (anadili Mandarin Çincesi), yetişkinler.
- Güven, Whisper'ın kendi belirsizliğidir; telaffuz için eğitilmiş bir ölçüt (ör. GOP) değildir.
