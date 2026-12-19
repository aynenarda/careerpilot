# Deney 1d: Hangi Whisper modelini kullanmalıyız?

Deney 1b ve 1c'nin bütün sonuçları Whisper small.en ile elde edildi, ama bu seçim hiç gerekçelendirilmedi. Başvurudaki iş adımı 1, her bileşen için en az iki alternatifin doğruluk, gecikme ve maliyet açısından karşılaştırılmasını öngörüyor. Bu deney konuşmadan metne bileşeni için bu karşılaştırmayı yapıyor.

## Kurulum

- **Modeller:** Whisper'ın dört İngilizce boyutu: tiny.en (39 M parametre), base.en (74 M), small.en (244 M), medium.en (769 M). Hepsi faster-whisper 1.2.1, int8, ışın genişliği 5.
- **Veri:** Deney 1b/1c ile aynı 400 kayıt: speechocean762 test, yetişkinler, tohum 42; 61 konuşmacı.
- **Makine:** Ekran kartı yok, 2 işlemci çekirdeği. Modeller aynı makinede sırayla çalıştırıldı, böylece süreler karşılaştırılabilir.
- **Sabit tutulanlar:** Konuşma süresi her modelde aynı Silero VAD'den geliyor. Değişen tek şey metne dönüştüren model.

Ölçülenler:

| Ölçüt | Tanım |
|---|---|
| Kelime hata oranı | Okunan cümleye göre |
| Kayıt başına süre | Yalnızca Whisper'ın işlem süresi |
| Akıcılık uyumu | Kelime hızı ile uzman akıcılık puanı arasındaki Spearman ρ (Deney 1b'deki ölçüm) |
| Telaffuz uyumu | Ortalama kelime güveni ile uzman doğruluk puanı arasındaki Spearman ρ (Deney 1c'deki ölçüm) |

Güven aralıkları konuşmacı bazlı bootstrap ile (2.000 tekrar); model farkları eşleştirilmiş olarak hesaplandı.

## Sonuçlar

Tam tablo: [`sonuclar/ozet.md`](sonuclar/ozet.md).

| Model | Kelime hata oranı | Kayıt başına süre | Gerçek zaman oranı | Akıcılık ρ | Telaffuz ρ |
|---|---|---|---|---|---|
| tiny.en | %32,5 | 364 ms | 0,09 | 0,63 | 0,70 |
| base.en | %24,3 | 720 ms | 0,19 | 0,67 | 0,69 |
| small.en | %20,2 | 2.163 ms | 0,58 | 0,69 | 0,66 |
| medium.en | %18,7 | 5.190 ms | 1,41 | 0,69 | 0,68 |

![Modeller](sonuclar/modeller.png)

small.en'e göre eşleştirilmiş farklar (%95 GA):

| Model | Kelime hata oranı | Akıcılık ρ | Telaffuz ρ |
|---|---|---|---|
| tiny.en | +12,2 puan (+8,8 – +16,0) | −0,05 (−0,09 – −0,02) | +0,04 (−0,01 – +0,09) |
| base.en | +4,1 puan (+1,7 – +6,8) | −0,01 (−0,04 – +0,01) | +0,03 (−0,01 – +0,07) |
| medium.en | −1,5 puan (−3,6 – +0,3) | 0,00 (−0,03 – +0,02) | +0,01 (−0,02 – +0,04) |

**1. Model büyüdükçe metin iyileşiyor, ama getirisi azalıyor.** tiny'den small'a kelime hata oranı 12 puan düşüyor. small'dan medium'a düşüş yalnızca 1,5 puan ve anlamlı değil. medium bu makinede gerçek zamandan yavaş: 1 saniyelik sesi 1,4 saniyede işliyor.

**2. Uzman puanlarıyla uyum neredeyse modelden bağımsız.** Telaffuz ρ'su dört modelde de aynı (0,66–0,70, farklar anlamsız). Akıcılık ρ'su base, small ve medium'da aynı; yalnızca tiny biraz geride (−0,05). Kelime hızı ve ortalama güven, tek tek kelimelerin doğruluğuna pek duyarlı değil. Bu yüzden ölçüm amacıyla büyük model gerekmiyor.

**3. Deney 1b ve 1c yeniden üretildi.** small.en ile akıcılık ρ 0,69 (Deney 1b: 0,69), kelime hata oranı %20,2 (%20,3) ve telaffuz ρ 0,66 (Deney 1c: 0,67).

## Karar önerisi

- **Mülakatın canlı döngüsünde base.en.** Her cevaptan sonra eksiklik tespiti ve takip sorusu bu metne dayanıyor ve aday bekliyor. base, small'un üçte biri sürede çalışıyor ve ölçümlerde ondan farksız.
- **Rapor için small.en ile yeniden işleme.** İçerik değerlendirmesi (STAR rubriği, eksik kavramlar) metnin kendisine dayanıyor. Bu yüzden seans bittikten sonra kayıtlar small ile yeniden metne çevrilebilir; bu adımda gecikme önemli değil.
- **medium bu donanımda gerekçelendirilemiyor:** small'dan anlamlı ölçüde iyi değil ve 2,4 kat yavaş.

## Çalıştırma

```bash
cd experiments/deney1d_stt
python calistir.py --model tiny.en     # her model için; --zaman-siniri ile parça parça
python calistir.py --model base.en
python calistir.py --model small.en
python calistir.py --model medium.en
python analiz.py
```

Veri, `../deney1b_akustik/veri/` altındaki parquet dosyasından okunur (bkz. Deney 1b). Kayıt seçimi ve yardımcı fonksiyonlar Deney 1c'nin `olcum.py` dosyasından gelir. 2 çekirdekte toplam süre yaklaşık 1 saat; bunun 35 dakikası medium.

## Sınırlılıklar

- **Kelime hata oranı yalnızca model hatası değil.** Referans, okunması istenen cümle. Konuşmacı bir kelimeyi yanlış okuduysa ve model bunu duyduğu gibi yazdıysa, bu da hata sayılıyor. Bu yüzden oranlar mutlak model doğruluğunu değil, modeller arasındaki farkı yorumlamak için kullanılmalı.
- **Süreler ekran kartı olmayan 2 çekirdekli bir makinede ölçüldü.** Ekran kartlı bir sunucuda bütün modeller çok daha hızlı olur ve sıralama korunsa da karar değişebilir.
- Okuma verisi, kısa cümleler, tek dil grubu. Serbest konuşmada metin hataları daha fazla ve içerik değerlendirmesine etkisi daha büyük olabilir.
- large-v3 ve distil-whisper gibi modeller denenmedi.

## Kaynaklar

- Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C. ve Sutskever, I. (2022). "Robust Speech Recognition via Large-Scale Weak Supervision", arXiv:2212.04356.
- SYSTRAN, faster-whisper 1.2.1: https://github.com/SYSTRAN/faster-whisper
- Zhang, J. vd. (2021). "speechocean762: An Open-Source Non-Native English Speech Corpus for Pronunciation Assessment", Interspeech 2021.
