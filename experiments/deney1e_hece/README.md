# Deney 1e: Hece dedektörünü iyileştirme

Deney 1b'de metne dönüştürmeden hesaplanan akustik konuşma hızı, uzman akıcılık puanıyla ρ = 0,51 verdi; Whisper'ın kelime hızı 0,69. Okunan cümlenin gerçek hece sayısı kullanıldığında ρ 0,75'e çıkıyordu. Yani sorun hece biriminde değil, dedektördeydi. Bu deney dedektörün parametrelerini ayarlayarak aradaki farkın ne kadarının kapanabileceğini ölçüyor.

## Yöntem

- **Ayar verisi:** speechocean762 **eğitim** bölümünden 500 yetişkin kaydı (67 konuşmacı). Test kümesiyle ortak konuşmacı yok; ayar sırasında test kayıtlarına hiç bakılmadı.
- **Test verisi:** Deney 1b/1c/1d ile aynı 400 kayıt (61 konuşmacı).
- **Referans hece sayısı:** Okunan cümlenin CMU telaffuz sözlüğündeki hece sayısı. Kelimelerin %99,9'u sözlükte var; 1b'deki kaba kuralın yerine geçiyor.
- **Izgara araması (480 ayar):**

  | Parametre | Değerler |
  |---|---|
  | Sessizlik eşiği | −15, −20, −25, −30, −35 dB |
  | Çukur derinliği | 0,5–4 dB |
  | Yoğunluk penceresi | 24–64 ms |
  | Seslilik eşiği | 0,25–0,60 |

- **İki seçim ölçütü:**
  - *Hece hedefli:* Dedektörün hece hızının gerçek hece hızıyla ρ'su. Uzman puanı kullanılmıyor.
  - *Akıcılık hedefli:* Dedektörün hece hızının uzman akıcılık puanıyla ρ'su. Yalnızca eğitim bölümünün puanları kullanılıyor.
- Konuşma süresi ve duraklamalar Deney 1b'deki gibi Silero VAD'den geliyor (≥ 0,3 sn).

## Sonuçlar

Tam tablo: [`sonuclar/ozet.md`](sonuclar/ozet.md). Izgaranın tamamı: `sonuclar/izgara_egitim.json`.

Seçilen ayar (hece hedefli): sessizlik eşiği −15 dB, çukur 3 dB, pencere 24 ms, seslilik eşiği 0,25. Varsayılan (de Jong ve Wempe, 2009): −25 dB, 2 dB, 64 ms, 0,45.

| Ölçüt (test kümesi) | Uzman akıcılık puanıyla ρ (%95 GA) |
|---|---|
| Akustik hece hızı, varsayılan (Deney 1b) | 0,51 (0,35–0,65) |
| **Akustik hece hızı, ayarlı** | **0,61 (0,47–0,71)** |
| Whisper base kelime hızı (Deney 1d) | 0,67 (0,53–0,78) |
| Whisper small kelime hızı (Deney 1b) | 0,69 (0,54–0,79) |
| Gerçek hece hızı (CMU, tavan) | 0,74 (0,61–0,82) |

![Hece ayarı](sonuclar/hece_ayari.png)

Eşleştirilmiş farklar (konuşmacı bazlı bootstrap):

| Karşılaştırma | Fark (%95 GA) |
|---|---|
| Ayarlı − varsayılan | +0,10 (+0,02 – +0,18) |
| Ayarlı − Whisper small | −0,08 (−0,16 – −0,01) |
| Ayarlı − Whisper base | −0,07 (−0,14 – 0,00) |

**1. Ayar, akıcılık uyumunu anlamlı ölçüde artırıyor.** Artış eğitim konuşmacılarında değil, onlardan tamamen ayrı test konuşmacılarında ölçüldü. Hız ile duraklamayı birleştiren akustik skor da 0,54'ten 0,62'ye çıkıyor.

**2. Fark kapanmıyor ama daralıyor.** Ayarlı akustik hız, Whisper small'un hâlâ anlamlı ölçüde gerisinde. Whisper base ile farkı ise sınırda: güven aralığı sıfıra değiyor.

**3. İyileşme heceleri daha doğru saymaktan gelmiyor.** Ayarlı dedektör test kümesinde heceleri daha çok fazla sayıyor: sayım hatası %20'den %36'ya çıkıyor, gerçek hece hızıyla ρ 0,71'den 0,66'ya düşüyor. Asıl fark, fazla saymanın akıcılık bantlarına nasıl dağıldığında:

| Akıcılık bandı | Varsayılan: bulunan ÷ gerçek hece | Ayarlı |
|---|---|---|
| 3–5 (n = 46) | 1,44 | 1,69 |
| 6–7 (n = 99) | 1,23 | 1,43 |
| 8–10 (n = 255) | 0,95 | 1,23 |

İki dedektör de akıcılığı düşük konuşmacılarda heceleri belirgin şekilde fazla sayıyor. Takılmalar, tekrarlar ve "ıı" gibi sesler de hece sayılıyor; bu yüzden yavaş konuşanlar olduklarından hızlı görünüyor. Ayarlı dedektörde bu fazla sayma bantlar arasında daha dengeli dağılıyor: en düşük ile en yüksek bant arasındaki oran 1,51'den 1,37'ye iniyor. Sıralama bozulmadığı için uyum artıyor. Bu yüzden ayarlı ölçüm artık tam anlamıyla bir "hece hızı" değil, konuşma bölgelerindeki ses etkinliğinin hızı olarak yorumlanmalı.

**4. Ayar, eğitimde iyi görünen hece doğruluğunu teste taşımadı.** Hece hedefli seçimde gerçek hece hızıyla ρ eğitimde 0,78'den 0,82'ye çıktı, testte ise 0,71'den 0,66'ya düştü. 480 ayar arasından seçim yapmak bu ölçütte aşırı uyuma yol açmış olabilir. Akıcılık uyumundaki artış ise testte korundu.

## Ne anlama geliyor?

Metne dönüştürme olmadan, yalnızca VAD ve ses yoğunluğuyla akıcılıkta ρ = 0,62'ye ulaşılabiliyor. Bu, Deney 1b'deki hibrit kararı değiştirmiyor: hız için Whisper hâlâ daha iyi ve sistemde zaten çalışıyor. Ama Whisper'ın kullanılamadığı durumlar için iyi bir yedek var: gizlilik gerekçesiyle sesin sunucuya gönderilmemesi ya da cihaz üzerinde çalışma gibi. Başvurudaki "videonun cihazda işlendiği" mimarinin ses için de mümkün olduğunu gösteriyor. Fazla saymayı azaltmanın açık yolu takılmaları ve dolgu seslerini ayrıca tespit etmek; bu bir sonraki adım.

## Çalıştırma

```bash
cd experiments/deney1e_hece
pip install cmudict
python hazirla.py     # ~20 sn; sesleri ve VAD bölgelerini onbellek/ altına yazar (git'e girmez)
python ayarla.py      # ~5 dk (2 çekirdek)
```

Veri `../deney1b_akustik/veri/data/` altındaki train ve test parquet dosyalarından okunur. Train dosyası şu komutla indirilir:
`huggingface-cli download mispeech/speechocean762 data/train-00000-of-00001.parquet --repo-type dataset --local-dir ../deney1b_akustik/veri`

## Sınırlılıklar

- Referans hece sayısı okunması istenen metne dayanıyor. Tekrarlayan ya da takılan bir konuşmacı gerçekten daha fazla hece üretir; bu yüzden "fazla sayma"nın bir kısmı gerçek olabilir.
- Okuma verisi ve tek dil grubu; serbest konuşmada takılma ve dolgu sesleri daha sık.
- Izgara dört parametreyle sınırlı.

## Kaynaklar

- de Jong, N. H. ve Wempe, T. (2009). "Praat script to detect syllable nuclei and measure speech rate automatically", *Behavior Research Methods*, 41(2), 385–390.
- CMU Pronouncing Dictionary: http://www.speech.cs.cmu.edu/cgi-bin/cmudict (Python paketi: cmudict)
- Zhang, J. vd. (2021). "speechocean762: An Open-Source Non-Native English Speech Corpus for Pronunciation Assessment", Interspeech 2021.
