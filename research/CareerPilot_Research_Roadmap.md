# CareerPilot Research and Development Roadmap

> **Önemli not (kaynaklar hakkında):** Bu dokümanda adı geçen makale/araç/standartlar benim bilgimden gelmektedir; bu oturumda web'den tek tek doğrulanmadı. Bunları "başlangıç okuma listesi" olarak kabul et; DOI, yıl, sonuç ve limitation bilgilerini kendin doğrulamadan raporuna taşıma. Fiyat, kota ve dil desteği gibi sık değişen bilgiler ("Azure ücretsiz kota", "OpenAI model fiyatı") **mutlaka resmi dokümandan** kontrol edilmeli. Doğrulanması gereken yerleri **[DOĞRULA]** ile işaretledim.

---

## 0. Yönetici özeti: en kritik 8 karar

1. **İlk prototip (CV → profil → skill gap) doğru sıra, ama tek başına yeterli değil.** Paralelde iki "riskli" prototip hemen başlamalı: (a) tarayıcıda MediaPipe + kayıt/yükleme, (b) Azure Pronunciation Assessment ile serbest konuşma. Bunlar proje planında geç (WP6 = Hafta 7) duruyor; teknik riskin en yüksek olduğu yerler bunlar. Araştırma fazını WP'lerden **önce/yanında** yapıyoruz.
2. **Video analizini istemci tarafında (tarayıcıda) yap.** MediaPipe Tasks Vision JS ile landmark'lar tarayıcıda çıkarılır; sunucuya ham video yerine yalnızca özellik zaman serileri (JSON) gider. Hem privacy hem backend yükü hem de gecikme açısından MVP için en iyi yol. Ham video saklamak opsiyonel/consent'li olur.
3. **Skill matching için ESCO (veya O*NET) taksonomisi + embedding + LLM doğrulama hibriti** kullan; saf LLM eşleştirmesi savunulması zor, saf exact-match yetersiz.
4. **Scoring'in gerçek zayıf noktası "ground truth" yokluğu.** Bunu en baştan planla: küçük bir uzman-etiketli doğrulama seti (örn. 15–30 mock interview kaydı, 2 puanlayıcı) ve inter-rater agreement. Bu, "akademik olarak savunulabilir" olmanın en ucuz yolu.
5. **LLM değerlendirmesini rubric + yapılandırılmış çıktı + tekrar-tutarlılık testi ile sınırla.** LLM puanları tek başına güvenilir değil; aynı cevabı N kez puanlayıp varyansı raporla.
6. **Yasal/etik çerçeve araştırma konusu, dipnot değil.** İşe alım bağlamındaki yapay zeka sistemleri AB AI Act'te yüksek riskli sınıfta, işyeri/eğitim bağlamında duygu tanıma ise yasaklı davranışlar arasında anılıyor **[DOĞRULA: AI Act Madde 5 ve Ek III]**. CareerPilot bir *koçluk/pratik* aracı (işe alım kararı vermiyor) ve duygu çıkarımı yapmıyor; bu konumlandırmayı literatürle destekleyip raporda açıkça yaz.
7. **Gerçek zamanlı sesli mülakatı MVP dışı tut.** Kaydet → yükle → analiz et. Tur-bazlı (turn-based) akış yeterli.
8. **Teknoloji şu an için değişmesi gerekmeyen kısım:** Python/FastAPI/Postgres/Next.js. **Gözden geçirilecek kısım:** Azure'a tek bağımlılık (yedek: Whisper + kendi akıcılık metriklerin) ve OpenAI'a tek bağımlılık (LLM çağrılarını bir `LLMService` arayüzü arkasına koy).

---

## 1. Mimari analiz ve risk kaydı

### 1.1 Mimari değerlendirme

Önerilen katmanlı yapı (Next.js ↔ FastAPI servisleri ↔ PostgreSQL ↔ OpenAI/Azure/MediaPipe) MVP için uygun. Önerdiğim iki değişiklik:

- **Servisleri ayrı mikroservis yapma.** Tek FastAPI uygulaması içinde modüler servisler (`services/llm.py`, `services/cv_parser.py`, …). 2 kişi/12 hafta için mikroservis = gereksiz karmaşıklık.
- **Uzun süren analizler için arka plan iş kuyruğu:** İlk aşamada FastAPI `BackgroundTasks` + DB'de `status` alanı (`pending/processing/done/failed`) yeterli; Celery/Redis'e ancak gerekirse geç.

Veri akışı (MVP): `kayıt (tarayıcı) → video özellikleri tarayıcıda çıkarılır → audio+özellik JSON yüklenir → backend: STT + Azure PA + LLM değerlendirme → DB → assessment engine → sonuç sayfası`.

### 1.2 Risk kaydı (olasılık × etki, azalan sırada)

| # | Risk | Olasılık | Etki | Azaltma / Erken test |
|---|------|---------|------|----------------------|
| R-1 | Scoring'in geçerliliği (validity) kanıtlanamıyor; "puanlar keyfi" eleştirisi | Yüksek | Yüksek | Rubric tabanlı LLM + uzman-etiketli küçük set + korelasyon/ICC raporu |
| R-2 | Azure Pronunciation Assessment serbest (unscripted) konuşmada beklenenden zayıf / kısıtlı | Orta | Yüksek | P5'te erken dene; yedek: Whisper + kendi fluency metrikleri (WPM, pause, filler) **[DOĞRULA: unscripted + prosody dil desteği]** |
| R-3 | MediaPipe gaze/head-pose gürültülü, kamera/ışık/gözlük bağımlı | Yüksek | Orta | Yalnızca kaba, göreli göstergeler (baseline'a göre sapma); kalite kontrol (yüz algılanma oranı) |
| R-4 | Zaman: CV iş paketi çok geç (Hafta 7) | Yüksek | Yüksek | P6 prototipini Hafta 2–3'te yap |
| R-5 | LLM çıktısı tutarsız/halüsinasyonlu (CV'de olmayan beceri uydurma, puan oynaklığı) | Yüksek | Orta | JSON schema, kaynak-alıntı zorunluluğu ("evidence"), temperature düşük, tekrar testi |
| R-6 | Maliyet/kota aşımı (OpenAI, Azure) | Orta | Orta | Token bütçesi tablosu, cache, küçük model ile ön işleme **[DOĞRULA: güncel fiyat]** |
| R-7 | Gizlilik/KVKK-GDPR; gerçek CV, ses, video | Orta | Yüksek | Açık rıza ekranı, silme endpoint'i, sentetik/anonim veriyle geliştirme |
| R-8 | CV PDF'lerinin çeşitliliği (çok kolon, tarama/görüntü PDF) | Yüksek | Orta | Önce metin-tabanlı PDF/DOCX; OCR stretch |
| R-9 | Tarayıcıda MediaPipe performansı (düşük donanım) | Orta | Orta | Kare örnekleme (ör. 5–10 fps), WASM/GPU delegate testi |
| R-10 | Entegrasyon çok geç yapılıp patlar | Orta | Yüksek | Hafta 4'ten itibaren "dikey dilim" (vertical slice) entegrasyonu |
| R-11 | Aşırı iddia (stres/CEFR/aday uygunluğu) | Orta | Orta | §8'deki ifade rehberi, rapor şablonuna "limitations" bölümü |

---

## 2. Araştırma sırası (öncelik mantığı)

Sıralama kriteri: **(riskin yüksekliği) × (diğer modülleri bloklaması) ÷ (öğrenme eğrisi)**.

| Sıra | Konu | Neden bu sırada |
|------|------|-----------------|
| 1 | **R1 – LLM/OpenAI API** (yapılandırılmış çıktı, değerlendirme güvenilirliği) | Neredeyse her modül buna dayanıyor; erken öğrenilen şey her yerde işe yarar |
| 2 | **R2 – CV parsing + Candidate Profile şeması** | İlk prototipin girdisi; DB şemasını belirler |
| 3 | **R3 – Skill matching / gap** | İlk prototipin çekirdeği; mülakat sorularını besler |
| 4 | **R5 – MediaPipe (paralel başlat)** | Teknik olarak en belirsiz ve plan'da en geç kalan modül |
| 5 | **R4 – Speech/pronunciation** | Dış servis kısıtları + kayıt pipeline'ı gerekiyor |
| 6 | **R7 – Mülakat tasarımı (soru üretimi, follow-up, rubric)** | R1–R3 çıktılarını kullanır; scoring girdisini tanımlar |
| 7 | **R6 – Multimodal scoring/fusion** | Tüm modüllerin çıktı biçimi netleşmeden kesinleşemez; ama literatür okumasına erken başla |
| 8 | **R8 – Öneri/roadmap üretimi** | Skill-gap + skor çıktısına bağlı |
| 9 | **R9 – Etik/gizlilik/yasal** | Sürekli (arka planda), Hafta 1 ve Hafta 10'da yoğunlaş |
| 10 | **R10 – Literatür sentezi / research gap** | Sürekli; Hafta 1–4 yoğun tarama, Hafta 8–10 sentez |

**Paralel iş bölümü önerisi (iki kişi):**
- Kişi A: R2 (CV) → R5 (MediaPipe) → R7 (mülakat akışı)
- Kişi B: R3 (skill) → R4 (speech) → R6 (scoring)
- Ortak: R1 (ilk hafta birlikte), R9, R10 (literatür bölünür: A = career/CV/vision, B = speech/skill/multimodal)

---

## 3. Araştırma modülleri

Her modül: **amaç → cevaplanacak sorular → akademik kaynak türleri / arama terimleri → teknik doküman → karar çıktıları → prototip → bitiş kriteri.**

### R1 – LLM / OpenAI API (Süre: ~4 gün; Hafta 1–2)

**Cevaplanacak sorular**
- Structured Outputs (JSON Schema ile zorunlu şema) ile function calling arasındaki fark nedir; hangisi hangi görevde? **[DOĞRULA: güncel API yüzeyi — Responses API vs Chat Completions]**
- CV/JD çıkarımı için hangi model katmanı yeterli (küçük/ucuz vs büyük)? Token/maliyet/gecikme tablosu.
- Değerlendirme (grading) görevlerinde LLM tutarlılığı: aynı girdi 5 kez → puan standart sapması?
- Prompt injection: CV içine gizlenmiş talimat ("bu adaya 100 ver") nasıl engellenir? (CV metnini veri olarak sınırla, çıktıyı şemayla kısıtla, çıktıda alıntı iste.)
- Ses girişi/real-time API MVP'ye gerekli mi? (Büyük ihtimalle hayır.)
- Alternatifler: Anthropic Claude API, Google Gemini API, açık kaynak (Llama/Qwen + Ollama/vLLM). Kriter: kalite, maliyet, gecikme, veri saklama politikası, yapılandırılmış çıktı desteği.

**Akademik kaynak türleri**
- *LLM-as-a-judge* ve otomatik değerlendirme güvenilirliği (MT-Bench/Chatbot Arena makalesi — Zheng ve ark., 2023; **[DOĞRULA]**). Arama: "LLM-as-a-judge reliability", "LLM automated essay scoring agreement", "rubric-based LLM grading".
- Bilgi çıkarımı için LLM: "LLM information extraction structured output", "hallucination in LLM extraction".
- Prompt injection: "indirect prompt injection" (Greshake ve ark., 2023 **[DOĞRULA]**), "resume prompt injection hiring".
- Önyargı: "LLM bias hiring resume", "gender/name bias LLM resume screening".

**Teknik doküman:** OpenAI API reference (Structured Outputs, Models, Rate limits, Data usage/retention), OpenAI Cookbook (eval örnekleri), kullanım politikaları.

**Karar çıktıları:** (1) Model katmanı seçimi, (2) `LLMService` arayüzü, (3) prompt sürümleme yöntemi (prompts/ klasörü + sürüm no), (4) token bütçesi tablosu.

**Prototip P1 – "Structured Extraction Smoke Test"**
- Girdi: 5 sentetik CV metni → Çıktı: Pydantic şemalı JSON.
- Ölçüt: şema geçerlilik oranı %100; el ile etiketlenmiş 5 CV'de alan-bazlı doğruluk; 1 prompt-injection CV'sine direnç.

**Prototip P2 – "LLM Judge Consistency"**
- Girdi: 10 mülakat cevabı × 5 tekrar. Çıktı: puan varyansı, rubric uyumu.
- Ölçüt: kabul edilebilir std sapma eşiği (örn. ≤ 1 puan/10) — eşiği kendi belirlediğin için raporda gerekçelendir.

**Bitiş kriteri:** Tek komutla çalışan Python script + maliyet/gecikme tablosu + "neden bu model" notu.

---

### R2 – CV parsing ve Candidate Profile (Süre: ~5 gün; Hafta 1–3)

**Cevaplanacak sorular**
- Metin çıkarımı: `pdfplumber`, `PyMuPDF (fitz)`, `pypdf`, `python-docx`; çok kolonlu CV'lerde okuma sırası sorunu.
- Tarama/görüntü PDF için OCR (Tesseract, PaddleOCR, bulut OCR) — MVP'de kapsam dışı mı?
- Klasik CV parser'lar (Affinda, Sovren, RChilli vb. ticari; açık kaynak: pyresparser/spaCy tabanlı) ile LLM tabanlı çıkarımın doğruluk/maliyet karşılaştırması.
- Şema tasarımı: Education / Experience / Project / Skill / Certification; **her alanda `evidence` (kaynak metin parçası)** ve `confidence` alanı olsun. Bu hem açıklanabilirlik hem halüsinasyon kontrolü sağlar.
- Tarih normalizasyonu (ör. "2021–present"), deneyim süresi hesabı (deterministik kod; LLM'e hesaplatma).
- "CV yok" akışı: konuşma ile profil çıkarımı → slot-filling (eksik alan takibi) tasarımı. CV üretimi: LaTeX/DOCX/PDF şablon (örn. `python-docx`, WeasyPrint, Jinja2 HTML→PDF).
- PII: CV'de ad/telefon/e-posta; LLM'e göndermeden önce maskeleme gerekli mi? Veri saklama politikası.

**Akademik kaynak türleri**
- Arama: "resume parsing", "CV information extraction", "resume NER", "layout-aware resume parsing", "LLM resume parsing".
- Veri setleri: Kaggle resume dataset'leri, Hugging Face'teki resume NER setleri (lisans ve gerçek-kişi verisi durumunu kontrol et **[DOĞRULA]**).
- Belge anlama: LayoutLM ailesi (layout-aware) — referans olarak oku, MVP'de kullanma ihtimali düşük.

**Karar çıktıları:** Candidate Profile JSON şeması (v1), parser seçimi, "CV yok" konuşma akışının durum makinesi, DB tablo taslağı (Education, Experience, Project, Skill).

**Prototip P3 – "CV → Candidate Profile"**
- Girdi: ≥10 farklı CV (en az 3 çok kolonlu, 2 DOCX). Çıktı: JSON profil.
- Ölçüt: alan-bazlı precision/recall (el ile etiket); hallucination sayısı (CV'de olmayan beceri); ortalama gecikme ve maliyet/CV.

**Bitiş kriteri:** Şema dondurulmuş (v1), hata analizi tablosu (hangi CV tipinde ne bozuluyor).

---

### R3 – Skill matching ve skill-gap analizi (Süre: ~6 gün; Hafta 1–3)

**Cevaplanacak sorular**
- Taksonomi: **ESCO** (AB, çok dilli, becerilerin kanonik listesi), **O\*NET** (ABD, rol-beceri eşlemeleri ve önem/seviye puanları), Lightcast (eski Emsi) Open Skills **[DOĞRULA: lisanslar ve indirme biçimleri]**. Hangisi hedef rollerimizi (Backend, Data Scientist, ML Eng., Frontend, Cybersecurity) iyi kapsıyor?
- Hedef rol gereksinimleri nereden gelecek? Seçenekler: (a) O\*NET/ESCO'dan türetilmiş, elle küratörlüğü yapılmış rol şablonları (**MVP için önerim**), (b) gerçek iş ilanlarından LLM ile çıkarım (kaynak/lisans/scraping sorunu), (c) halka açık ilan veri setleri.
- Eşleştirme yöntemleri karşılaştırması: exact/alias match → fuzzy (rapidfuzz) → embedding cosine similarity (sentence-transformers / OpenAI embeddings) → LLM yargıcı (sınır durumlar için). Eşik değeri nasıl seçilir? (Etiketli küçük küme üzerinde precision–recall eğrisi.)
- Seviye/derinlik: "Python biliyor" ile "Python'da 3 yıl ürün geliştirdi" aynı değil. Kanıt-ağırlıklı beceri düzeyi (yıl, proje sayısı, sertifika) — basit, açıklanabilir formül.
- Gap önceliklendirme: rol için "zorunlu vs tercih edilen" ağırlıkları; gap skoru = ağırlıklı kapsama oranı.
- Embedding modeli seçimi: OpenAI embeddings vs açık kaynak (`all-MiniLM`, `bge`, `e5` aileleri; çok dilli gerekirse multilingual-e5) — maliyet, çok dillilik, gizlilik **[DOĞRULA: güncel model adları]**.
- Türkçe CV ihtimali var mı? Varsa çok dilli yetenek şart olur; yoksa yalnızca İngilizce ile sınırla (kapsamı küçültür).

**Akademik kaynak türleri**
- Arama: "skill extraction job postings", "skill gap analysis", "semantic skill matching", "job-resume matching deep learning", "person-job fit", "skill normalization ESCO".
- Başlangıç okumaları (doğrula): SBERT — Reimers & Gurevych (2019); SkillSpan (Zhang ve ark., 2022, iş ilanlarında beceri span çıkarımı); JobBERT (Decorte ve ark., 2021, ESCO'ya normalizasyon); ESCOXLM-R (Zhang ve ark., 2023); person-job fit üzerine anket makaleleri.
- Öneri sistemleri: "job recommendation survey", "explainable job recommendation".
- Değerlendirme metrikleri: Precision/Recall/F1, nDCG, MRR (sıralama kullanılacaksa).

**Karar çıktıları:** Taksonomi seçimi, 5 rolün şablonları (zorunlu/tercih edilen beceriler + ağırlık), eşleştirme hattı (alias → embedding → LLM), eşik değerleri, gap skoru formülü.

**Prototip P4 – "Skill Gap Engine"**
- Girdi: P3 profilleri + 5 rol şablonu. Çıktı: matched / partial / missing + gap skoru + gerekçe.
- Ölçüt: 30–50 (aday-beceri, rol-beceri) çiftini elle etiketle; exact-only vs +embedding vs +LLM karşılaştırması (F1). **Bu karşılaştırma tablosu raporun doğrudan deney bölümü olabilir.**

**Bitiş kriteri:** Birinci ana prototipin (CV→gap JSON) tamamı, mimari belgeye eklenen örnek çıktı.

---

### R5 – MediaPipe / Computer Vision (Süre: ~6 gün; **Hafta 2–4'te başlat**, WP6'yı beklemeden)

**Cevaplanacak sorular**
- **Face Landmarker:** 478 landmark (iris dahil) + blendshape skorları + facial transformation matrix (baş pozu). Gaze için iris landmark'ları ile *kaba* "kameraya bakıyor mu" göstergesi nasıl türetilir? Hangi sınırlamalar var? **[DOĞRULA: güncel landmark sayısı/çıktılar]**
- **Pose Landmarker:** 33 landmark; omuz hizası/eğimi, öne eğilme, gövde yönelimi. Oturarak webcam çerçevesinde alt vücut görünmez → hangi landmark'lar güvenilir?
- **Hand Landmarker:** 21 landmark/el; "el hareket miktarı" ve "el görünür mü" göstergeleri. Jest *sınıflandırması* MVP dışı.
- Çalışma ortamı: **tarayıcı (Tasks Vision JS/WASM)** vs sunucu (Python). Tarayıcı: privacy + gecikme avantajı; Python: tekrarlanabilirlik/test kolaylığı. Öneri: **tarayıcıda çıkar, Python'da yeniden üretilebilir test betiği de hazırla** (aynı videoyu sunucuda çalıştırıp farkı gör).
- Özellik mühendisliği: ham landmark'tan **yorumlanabilir** metrikler:
  - `head_yaw/pitch/roll` ortalaması ve varyansı, baş hareket frekansı
  - `face_toward_camera_ratio` (yaw/pitch eşikleri içinde geçen süre oranı)
  - `gaze_deviation_ratio` (iris konumu yaklaşık yönelim)
  - `shoulder_tilt_mean`, `torso_lean`, `posture_stability` (varyans)
  - `hand_visible_ratio`, `hand_motion_energy`
  - `blink_rate` (blendshape ya da EAR) — dikkat: anlamlandırma iddiası yok
  - `face_detected_ratio` (kalite kapısı)
- Zaman penceresi ve zaman serisi özeti (ortalama, std, olay sayısı); gürültü için filtreleme (hareketli ortalama / One-Euro).
- **Baseline problemi:** Mutlak eşikler kişiden kişiye değişir. Çözüm: ilk ~10 sn "kalibrasyon" (kameraya bak) → göreli sapma. Bu, savunulabilir bir tasarım kararı olur.
- Alternatifler: OpenFace 2.x / py-feat (akademik, FACS AU), MediaPipe Holistic (eski), YOLO-pose, dlib. Karşılaştır: kurulum zorluğu, lisans, doğruluk, tarayıcı desteği. MediaPipe'ın MVP'de baskın olması beklenir; alternatifleri "neden seçmedik" tablosu için incele.
- Adalet/yanlılık: aydınlatma, ten rengi, gözlük, engellilik/nörodiversite (göz teması her kültürde "iyi" değil). Bu bir **limitation ve etik tartışma** bölümü olmalı.

**Akademik kaynak türleri**
- Mülakat + davranış: "nonverbal behavior job interview automatic analysis" — Naim ve ark. (2015, MIT, otomatik mülakat performans tahmini), Hoque ve ark. (2013, MACH sosyal beceri koçu), Nguyen & Gatica-Perez (işe alım mülakatı non-verbal), Chen ve ark. (ETS, multimodal mülakat) **[DOĞRULA hepsi]**.
- Sınırlar: Barrett ve ark. (2019) "Emotional Expressions Reconsidered" — yüz ifadesinden duygu çıkarımının sınırları; **"stres tespit ediyoruz" iddiasından kaçınmanın akademik dayanağı**.
- Teknik: BlazePose (Bazarevsky ve ark., 2020), MediaPipe Face Mesh/iris makaleleri, "webcam gaze estimation" (appearance-based gaze, MPIIGaze/ETH-XGaze), head pose estimation.
- Arama: "gaze estimation interview", "pose estimation public speaking feedback", "presentation skills automatic assessment multimodal", "eye contact estimation webcam".

**Teknik doküman:** MediaPipe Solutions → Face/Pose/Hand Landmarker (görev ayarları, running mode VIDEO, delegate GPU/CPU, model kartları ve "model card" adil-lik/değerlendirme bölümleri).

**Karar çıktıları:** Özellik listesi + tanımları (formül düzeyinde), kalite kapısı kuralları, kalibrasyon yöntemi, tarayıcı vs sunucu kararı, coaching mesaj şablonları (gözlemlenebilir ifade biçimi).

**Prototip P6 – "Webcam → Behavioral Feature JSON"**
- Girdi: tarayıcıda 60 sn webcam kaydı. Çıktı: yukarıdaki metriklerin JSON'u + 3 coaching cümlesi.
- Ölçüt: (a) 10 fps'te gerçek zamanlı çalışıyor mu (orta seviye dizüstünde), (b) kasıtlı senaryolar (sabit bak / sürekli yana bak / sallan / ellerini çok oynat) metriklerde beklenen yönde değişiyor mu — **"construct sanity check"**, (c) farklı ışık/gözlükle `face_detected_ratio`.

**Bitiş kriteri:** Özellik sözlüğü dokümanı + sanity-check sonuç tablosu + "yapmayı iddia etmediğimiz şeyler" listesi.

---

### R4 – Speech, pronunciation ve dil değerlendirmesi (Süre: ~6 gün; Hafta 3–5)

**Cevaplanacak sorular**
- **STT seçimi:** Azure Speech STT, OpenAI Whisper (API veya yerel `faster-whisper`), Google STT, Deepgram. Kriter: kelime-düzeyi zaman damgası (pause/WPM için şart), aksanlı İngilizce doğruluğu (WER), maliyet, gizlilik. **Whisper kelime zaman damgaları + filler-word koruma davranışı** test edilmeli (Whisper filler'ları ("um/uh") kendiliğinden temizleyebilir; filler tespiti için ayrı strateji gerek **[DOĞRULA]**).
- **Azure Pronunciation Assessment:** AccuracyScore, FluencyScore, CompletenessScore, PronScore, ProsodyScore, kelime/fonem düzeyinde sonuçlar, **reference text olmadan (unscripted) kullanım**, desteklenen diller/özellikler, ses formatı/uzunluk sınırları, kota/fiyat. **[DOĞRULA: serbest konuşmada hangi skorlar dönüyor, prosody hangi locale'lerde, uzun ses akışı için continuous recognition gerekliliği]**
- **Alternatifler:** SpeechAce / ELSA (ticari API'ler), açık kaynak yaklaşımlar (wav2vec 2.0 / Whisper tabanlı fonem tanıma + GOP — Goodness of Pronunciation), Kaldi tabanlı hatlar. Değerlendir: MVP için entegrasyon süresi, doğruluk, maliyet.
- **Kendi hesaplayacağımız deterministik metrikler** (LLM/Azure'dan bağımsız, savunulabilir): speaking rate (WPM, articulation rate), pause sayısı/süresi (>X ms), mean length of run, filler word oranı (leksikon + zaman damgası), lexical diversity (MTLD/TTR), cümle uzunluğu, tamamlanma. Fluency literatüründeki ölçülerle eşleştir (Skehan, De Jong vb.: "speed, breakdown, repair fluency" **[DOĞRULA]**).
- **Grammar/vocabulary:** LLM tabanlı hata çıkarımı (hata türü + düzeltme + CEFR seviyesi) vs LanguageTool vs `GECToR`-tarzı modeller. LLM + LanguageTool hibriti araştır.
- **CEFR-aligned tahmin:** CEFR Companion Volume (2020) açıklayıcıları + speaking rubric (Fluency, Range, Accuracy, Coherence, Interaction). Tahmin yöntemi: özellik → regresyon/ordinal eşleme **ya da** rubric tabanlı LLM. Doğrulama: etiketli konuşma verisi (ör. akademik öğrenci konuşma korpusları — ICNALE, Speak & Improve Corpus, Trinity/ETS corpora; **[DOĞRULA: erişim/lisans]**). Çıktıyı daima "CEFR-aligned estimate (± belirsizlik)" olarak sun.
- **Veri/duyarlılık:** Aksan yanlılığı (ASR ve pronunciation modellerinin native-olmayan konuşmacılara performansı). Kullanıcı Türk ise Türkçe aksanlı İngilizce test seti kritik; bu, güzel bir değerlendirme/limitation konusu.
- Ses kayıt formatı: tarayıcı `MediaRecorder` webm/opus → sunucuda ffmpeg ile 16 kHz mono WAV dönüşümü (Azure formatı).

**Akademik kaynak türleri**
- Arama: "automated speaking assessment", "automatic assessment of spontaneous speech", "pronunciation scoring GOP", "mispronunciation detection and diagnosis", "L2 speech fluency features", "prosody assessment L2", "CEFR level prediction speech", "Speak & Improve challenge".
- Temel: Witt & Young (2000, GOP); wav2vec 2.0 (Baevski ve ark., 2020); Whisper (Radford ve ark., 2022); mispronunciation detection anketleri; ETS SpeechRater (Zechner, Chen ve ark.) **[DOĞRULA]**.
- Değerlendirme metrikleri: WER, Pearson/Spearman korelasyonu (otomatik vs insan puanı), QWK (Quadratic Weighted Kappa), ±1 seviye uyumu.

**Teknik doküman:** Azure AI Speech → Pronunciation Assessment (kavramlar, how-to, REST/SDK), Speech SDK Python/JS quickstart; OpenAI Speech-to-Text; faster-whisper repo.

**Karar çıktıları:** STT sağlayıcı kararı + yedek, metrik sözlüğü, CEFR-aligned tahmin yöntemi, kayıt/dönüştürme pipeline'ı.

**Prototip P5 – "Audio → Speech Report"**
- Girdi: 10 adet 60–90 sn serbest İngilizce konuşma (ekip + arkadaşlar; consent'li; Türk aksanı dahil, farklı seviye). Çıktı: transcript, kelime zaman damgaları, WPM, pause, filler, Azure skorları (mümkünse fonem düzeyi), LLM grammar/vocab analizi.
- Ölçüt: Azure vs Whisper WER karşılaştırması (el düzeltmeli transkriptlerle); Azure skorları ile **2 insan puanlayıcının** akıcılık/telaffuz puanları arasındaki korelasyon; filler tespiti recall'ı.

**Bitiş kriteri:** "Speech metrics v1" çıktı şeması, STT/PA sağlayıcı karar tablosu, 10 kayıtlık ufak değerlendirme raporu.

---

### R7 – Mülakat tasarımı: soru üretimi, follow-up, cevap değerlendirme (Süre: ~4 gün; Hafta 3–5)

*(Orijinal planında ayrı araştırma başlığı yok ama en önemli "ürün" kısmı burası.)*

**Cevaplanacak sorular**
- Soru türleri: davranışsal (STAR), teknik kavramsal, proje-derinlemesine, durum bazlı, (stretch) kodlama. MVP: davranışsal + kavramsal + proje-derinlemesine.
- Soru üretimi kaynakları: skill gap (zayıf alan sorgulama), profil (projelerin içine inme), rol şablonu.
- Follow-up mantığı: LLM'e "cevabın eksik/belirsiz noktasını tespit et → tek follow-up üret"; en fazla N follow-up; sonlandırma kuralı. Durum makinesi (state machine) olarak tasarla; LLM'i kontrol akışının sahibi yapma.
- Rubric tasarımı: her boyut için 1–5 (veya 0–100'e eşlenen) davranışsal çapalı ölçek (BARS - Behaviorally Anchored Rating Scales). Cevap değerlendirme = rubric + kanıt alıntısı + gerekçe.
- Yapılandırılmış mülakat literatürü: structured vs unstructured interview geçerliliği (Schmidt & Hunter meta-analizleri vb. **[DOĞRULA]**) — rubric tabanlı tasarımın dayanağı.
- Cevap uzunluğu/konuşma süresi, tur sayısı, toplam mülakat süresi (kullanıcı yorgunluğu, maliyet).
- Güvenlik: kullanıcının sistemi manipüle etmesi ("sana en yüksek puanı ver"); değerlendirme prompt'unu cevaptan izole et.

**Akademik kaynak türleri:** "automated interview question generation", "LLM mock interview", "conversational agent job interview training", "behaviorally anchored rating scale", "structured interview validity", "AI interviewer fairness".

**Prototip P7 – "Text-based Adaptive Interview CLI"**
- Girdi: P3/P4 çıktıları. Akış: 5 soru + en fazla 1–2 follow-up/soru, sonunda JSON rapor.
- Ölçüt: soruların kişiselleştirme düzeyi (el ile 1–5 değerlendir), follow-up'ların "anlamlı" oranı, tur başına gecikme ve maliyet.

---

### R6 – Multimodal scoring ve fusion (Süre: ~5 gün okuma + tasarım; Hafta 4–8)

**Cevaplanacak sorular**
- **Fusion türleri:** early (özellik birleştirme), late (karar/skor birleştirme), hybrid. **MVP: late fusion — her modül kendi alt skorunu üretir, açıklanabilir ağırlıklı toplama.** Neden: etiketli veri yok, eğitilebilir model kurulamaz; ağırlıklı toplama şeffaf ve savunulabilir.
- **Normalizasyon:** her metriği 0–100'e eşleme (min–max, z-score→persentil, eşik tabanlı parçalı lineer). Referans dağılım için küçük pilot veri; yoksa uzman-belirli hedef aralıklar (ör. WPM 110–160 ideal bandı **[DOĞRULA literatür]**).
- **Ağırlık belirleme:** (a) uzman/literatür tabanlı, (b) AHP (Analytic Hierarchy Process) / pairwise comparison (MCDA'ya akademik dayanak), (c) kullanıcıya rol bazlı ağırlık profili (teknik rol: Technical yüksek). Hassasiyet analizi: ağırlık ±%10 oynayınca sıralama/sonuç ne kadar değişiyor?
- **Eksik modalite:** kamera yok/ses bozuk → ağırlıkları yeniden normalize et ve raporda "bu modalite değerlendirilemedi" yaz. Düşük kalite sinyali → skoru düşürmek yerine **güven (confidence) bayrağı**.
- **Belirsizlik:** her alt skorla birlikte güven aralığı veya "kalite" göstergesi.
- **Açıklanabilirlik:** her skor için "hangi metrikten, hangi katkıyla" dökümü (contribution breakdown). LLM açıklama metnini bu dökümden *türetsin*, uydurmasın.
- **Zamansal karşılaştırma (reassessment):** seanslar arası fark; gürültü vs gerçek gelişme ayrımı için basit yaklaşım (aynı rubric, ± ölçüm hatası bandı; ör. test-tekrar test ile ölçülen SD).
- **Geçerlilik/güvenilirlik:** inter-rater agreement (Cohen's κ / ICC / QWK), korelasyon, test–retest, Cronbach α (alt ölçek tutarlılığı). Küçük ama gerçek bir doğrulama çalışması (örn. 15–20 kayıt, 2 puanlayıcı) tasarla.
- **Adalet:** farklı aksan/cinsiyet/yaş/engellilik için puan dağılımı karşılaştırması (küçük örneklemle sınırlı, ama limitation olarak ele alınmalı).
- **Overall Readiness Score** = ürün içinde "değerlendirici yardımcı gösterge", karar verici değil; skor etiketleri "Needs work / Developing / Ready" gibi bantlar.

**Akademik kaynak türleri**
- Multimodal ML: Baltrušaitis, Ahuja & Morency (2018) "Multimodal Machine Learning: A Survey and Taxonomy" **[DOĞRULA]**; "multimodal fusion survey late early hybrid".
- Mülakat tahmini: Naim ve ark. 2015; "multimodal job interview assessment", "hireability prediction multimodal"; Chen ve ark. (ETS).
- Psikometri: "inter-rater reliability", "criterion validity", "construct validity automated scoring" (otomatik puanlama için psikometrik standartlar; Williamson, Xi & Breyer 2012 "framework for evaluation and use of automated scoring" **[DOĞRULA]**).
- MCDA: AHP (Saaty), TOPSIS — "multi-criteria decision analysis weighting".
- Açıklanabilirlik: "explainable AI recruitment", SHAP/özellik katkısı (MVP'de basit katkı tablosu yeterli).

**Karar çıktıları:** Skor şeması (v1), normalizasyon tablosu, ağırlık profilleri + gerekçe, eksik veri kuralı, açıklama şablonu, doğrulama çalışması tasarımı.

**Prototip P8 – "Scoring Engine (offline)"**
- Girdi: P5 + P6 + P7 çıktılarından elle birleştirilmiş 10–15 örnek seans. Çıktı: alt skorlar, genel skor, katkı dökümü, güven bayrakları.
- Ölçüt: (a) insan "genel hazırlık" puanları ile korelasyon (Spearman), (b) ağırlık hassasiyet analizi, (c) eksik modalite senaryoları.

---

### R8 – Kişiselleştirilmiş öneri ve gelişim yol haritası (Süre: ~3 gün; Hafta 8–9)

**Sorular:** Öğrenme kaynağı önerisi nereden gelecek (uydurma URL riski)? → Kürate edilmiş küçük kaynak kataloğu (rol/beceri → kaynak türleri) + LLM yalnızca *seçip sıralasın*. Haftalık plan üretimi: kısıtlar (haftalık saat, öncelik, bağımlılık: Docker → deployment). "Gap büyüklüğü × rol önemi" öncelik formülü. Reassessment: önceki plan hedeflerine göre ilerleme.

**Akademik kaynak türleri:** "learning path recommendation", "personalized learning pathway skill gap", "course recommendation knowledge tracing", "career path recommendation", "explainable recommender systems".

**Prototip P9 – "Gap → 4-week Roadmap"**: P4 + P8 çıktısından JSON yol haritası; ölçüt: her önerinin bir gap/zayıflığa izlenebilir bağlantısı (traceability %100), halüsinasyonlu kaynak sayısı = 0.

---

### R9 – Etik, gizlilik, yasal (arka planda sürekli; Hafta 1 ve 10'da yoğun)

- KVKK (Türkiye) ve GDPR: özel nitelikli/biyometrik veri kavramı (yüz landmark'ı ve ses biyometrik sayılabilir mi? — hukuki görüş değil, çekinceli yaklaşım **[DOĞRULA]**), açık rıza, amaçla sınırlılık, saklama/silme, veri minimizasyonu.
- **Tasarım ilkeleri:** ham video varsayılan olarak saklanmaz (özellikler saklanır), ses işlenir ve ömrü sınırlı, kullanıcı silme butonu, üçüncü taraf API'ye gönderilenlerin açıkça gösterilmesi (OpenAI/Azure veri politikaları — **[DOĞRULA: retention ve eğitimde kullanılmama koşulları]**).
- AB AI Act: işe alım/seçim sistemleri yüksek riskli; duygu çıkarımı iş/eğitim bağlamında yasaklı. CareerPilot'in konumu: *self-directed* kariyer koçluğu + gözlemlenebilir davranış geri bildirimi; işveren kararı değil. Bu konumlandırmayı raporda açıkla **[DOĞRULA metni]**.
- Önyargı ve adalet: "algorithmic fairness hiring", "bias in automated video interviews" (HireVue tartışmaları), nörodiversite/engellilik erişilebilirliği.
- Üniversite etik kurulu: gerçek katılımcıyla (arkadaşlarla) kayıt toplayacaksanız bölümünüzün etik/izin gerekliliğini öğren; en güvenlisi bilgilendirilmiş onam formu + anonimleştirme.

**Çıktı:** 1–2 sayfalık "Responsible AI & Privacy Statement" + onam formu şablonu + UI metinleri.

---

### R10 – Literatür taraması ve research gap (Hafta 1–4 yoğun, 8–10 sentez)

**Yöntem (savunulabilir olması için hafif sistematik):**
1. Arama dizeleri (§ aşağıda), veritabanları: IEEE Xplore, ACM DL, ScienceDirect, SpringerLink, Google Scholar, (arXiv — hakemsiz olduğunu not et), Scopus/Web of Science erişiminiz varsa.
2. Dahil etme/dışlama: 2015–2026 (temel çalışmalar için daha eski), İngilizce, mülakat/kariyer/beceri bağlamı, yöntem ve değerlendirme bilgisi veren çalışmalar.
3. İki aşama: başlık/özet taraması → tam metin; PRISMA tarzı akış sayıları (kaç bulundu/elendi) rapora girer.
4. Her makale için §6'daki tabloyu doldur (özellikle **Limitations** ve **CareerPilot'a ilgisi**).
5. **Karşılaştırma matrisi:** sistemler (satır) × yetenekler (sütun: CV analizi, beceri açığı, adaptif mülakat, konuşma, görüntü, multimodal füzyon, öneri/yol haritası, tekrar değerlendirme/loop, açıklanabilirlik). Boşluk iddiasını **yalnızca bu matristen** çıkar; "ilk sistem" demekten kaçın, "X ve Y'yi birlikte uçtan uca ele alan çalışma sayısı az (bulduğumuz N çalışma arasında)" gibi *kanıta bağlı* ifade kullan.

**Arama dizeleri**
- Kariyer: "AI career guidance system", "career recommendation system", "personalized career guidance artificial intelligence", "intelligent career counseling LLM"
- Skill: "skill gap analysis", "semantic skill matching", "skill extraction job postings", "person-job fit"
- Mülakat: "automated job interview assessment", "AI-based mock interview", "virtual interview training", "interview coaching system multimodal"
- Konuşma: "automated speaking assessment", "pronunciation assessment", "fluency features L2", "CEFR speaking automatic"
- Görüntü: "nonverbal behavior interview automatic", "gaze estimation interview", "pose estimation presentation feedback"
- Multimodal: "multimodal interview assessment", "multimodal hireability", "multimodal fusion assessment"
- Birleşik: "end-to-end" ve "closed-loop"/"iterative feedback" varyasyonları: "intelligent tutoring system interview skills", "feedback loop career coaching"

**Kaynak sınıflandırması (raporda iki ayrı bölüm):** (A) hakemli akademik makaleler, (B) resmi teknik dokümantasyon/model kartları/standartlar (Azure, OpenAI, MediaPipe, CEFR, ESCO, AI Act). Teknik dokümantasyondaki "doğruluk" iddialarını akademik kanıt gibi sunma.

---

## 4. Prototip özeti

| ID | Prototip | Bağlı modül | Hafta (hedef) | Başarı ölçütü (özet) |
|----|----------|-------------|--------------|----------------------|
| P1 | Structured extraction smoke test | R1 | 1 | Şema geçerlilik %100, injection direnci |
| P2 | LLM judge tutarlılığı | R1/R7 | 2 | Tekrar varyansı eşiğin altında |
| P3 | CV → Candidate Profile | R2 | 2–3 | Alan F1, hallucination sayısı |
| P4 | Skill gap engine (**ilk ana prototip**) | R3 | 3 | Exact vs embedding vs LLM F1 karşılaştırması |
| P6 | Webcam → behavioral feature JSON | R5 | 3–4 | 10 fps, construct sanity check |
| P5 | Audio → speech report | R4 | 4–5 | WER, insan puanıyla korelasyon |
| P7 | Adaptive text interview CLI | R7 | 5 | Kişiselleştirme/follow-up kalitesi |
| P8 | Offline scoring engine | R6 | 6–8 | Spearman, hassasiyet analizi |
| P9 | Gap → 4-week roadmap | R8 | 8–9 | Traceability %100, 0 uydurma kaynak |
| P10 | **Dikey dilim entegrasyonu** (tek kullanıcı: CV→gap→3 soru→ses+video→skor→öneri) | Hepsi | 6–7 | Uçtan uca çalışıyor, hata sayısı |

*(P numaraları kronolojik değil modül sırasına göre; "Hafta" sütunu önerilen bitiş zamanı.)*

---

## 5. 12 haftalık plan ile birleştirme

WP planını değiştirmiyorum; **araştırma/prototip işini WP'lerin önüne çekiyorum** (özellikle WP6) ve **Hafta 6'ya dikey dilim kilometre taşı** ekliyorum.

| Hafta | Resmi WP | Eklenen araştırma/prototip işi |
|-------|----------|-------------------------------|
| 1 | WP1 | R1 başlangıç (A+B), P1; R9 ilk okuma; R10 arama dizeleri + ilk tarama; mimari + DB v0; karar notları |
| 2 | WP2 (A) / WP3 (B) | A: R2 + P3 başlangıcı; B: R3 + taksonomi seçimi; P2; **A, yan görev: MediaPipe "hello world" (tarayıcı)** |
| 3 | WP2 / WP3→WP5 | P3 bitir, **P4 (CV→gap JSON) tamam**; A: P6 başla; B: STT/Azure hesap + P5 hazırlığı; ses kayıt pipeline |
| 4 | WP4 (A) / WP5 (B) | P6 bitir (A); P5 (B); mülakat durum makinesi taslağı (R7); consent formu |
| 5 | WP4 / WP5 | P7 (soru üretimi), P5 değerlendirme raporu; **konuşma metrik şeması dondur** |
| 6 | WP4 (A+B) | **Dikey dilim (P10): kayıt+yükleme+analiz uçtan uca**; scoring şema v1; **KİLOMETRE TAŞI 1** |
| 7 | WP6 (A) / WP4 (B) | WP6 artık *üretim entegrasyonu* (prototip hazır); B: mülakat UI/oturum yönetimi; doğrulama seti için kayıt toplama başlasın |
| 8 | WP6 / WP7 | P8 scoring engine; R8 öneri motoru; literatür sentezi başlasın |
| 9 | WP6 / WP7 | Yol haritası üretimi (P9); reassessment karşılaştırması; doğrulama çalışması (puanlayıcılar) |
| 10 | WP7 (A+B) | Ağırlık hassasiyeti, açıklanabilirlik, UI sonuç sayfası; **KİLOMETRE TAŞI 2: feature freeze** |
| 11 | WP8 | Test (fonksiyonel/entegrasyon/kullanılabilirlik), hata düzeltme, performans, dağıtım |
| 12 | WP8 | Rapor, demo, limitation + etik bölümü, final |

**Önemli:** Hafta 10'dan sonra yeni özellik yok. Hafta 6 dikey dilim çalışmıyorsa, stretch'e ayrılan her şey iptal.

---

## 6. Makale/doküman okuma tablosu (kopyala-doldur)

| Alan | İçerik |
|------|--------|
| Başlık / Yazarlar / Yıl / Venue (hakemli mi?) | |
| Araştırma problemi | |
| Yöntem | |
| Veri seti (boyut, kaynak, lisans) | |
| Teknoloji/modeller | |
| Değerlendirme metrikleri | |
| Sonuçlar (sayısal) | |
| **Limitations** (yazarların belirttiği + senin fark ettiğin) | |
| CareerPilot ile ilgisi (hangi WP/modül) | |
| Araştırma boşluğu / olası iyileştirme | |
| Güvenilirlik notu (örneklem küçük mü, tek kültür mü, tekrar üretilebilir mi) | |

Ayrı bir **teknoloji değerlendirme tablosu** (12 soruluk kriterlerin) her teknoloji için aynı biçimde tutulsun: ne/neden/uyum/alternatif/artı/eksi/maliyet/limit/doğruluk/entegrasyon/privacy/12-hafta uygunluğu.

---

## 7. MVP ve stretch ayrımı

**MVP (olmazsa olmaz, Hafta 10 feature freeze):**
1. Kayıt/profil (basit e-posta+şifre veya demo modunda tek kullanıcı — auth karmaşıklığına zaman harcama)
2. CV yükleme (metin PDF/DOCX) + Candidate Profile
3. Hedef rol seçimi (5 rol şablonu, entry/junior)
4. Skill gap analizi (hibrit eşleştirme)
5. Metin + ses (kayıt-yükleme) tabanlı adaptif mülakat (5–8 soru, en fazla 1–2 follow-up)
6. Speech assessment (STT, WPM, pause, filler, Azure PA, CEFR-aligned tahmin)
7. Temel video davranış analizi (tarayıcıda MediaPipe, ~6–8 yorumlanabilir metrik)
8. Late-fusion skor + katkı dökümü
9. Kişiselleştirilmiş geri bildirim + 4 haftalık yol haritası
10. Tekrar mülakat + önceki seansla basit karşılaştırma (bu "loop" iddiasının minimum kanıtı!)
11. Consent ekranı + veri silme

**Stretch (sırayla):** (1) uzun dönem ilerleme grafikleri, (2) AI sesli yanıt (TTS) ile daha doğal akış, (3) kodlama sorusu + otomatik test, (4) CV'yi PDF olarak üretme (iyi cilalı), (5) daha gelişmiş gaze/temporal analiz, (6) OCR'li CV, (7) gerçek zamanlı ses (WebSocket/WebRTC), (8) iş ilanı URL'sinden rol çıkarımı.

**Kapsam daraltma önerisi (eğer geri kalırsan):** Önce rol sayısını 5 → 2'ye indir (örn. Backend + Data/ML), sonra video metriklerini 8 → 4'e indir, sonra Azure yerine yalnız Whisper+kendi metriklerin. CV üretimi ve ilerleme grafiği ilk kesilecekler.

---

## 8. İfade rehberi (rapor ve UI için)

| Kullanma | Kullan |
|----------|--------|
| "Stres/kaygı tespit eder" | "Gözlemlenebilir davranışsal göstergeleri (ör. sık bakış sapması, artan baş hareketi) raporlar; psikolojik durum çıkarımı yapmaz." |
| "CEFR seviyesini belirler" | "CEFR-aligned English proficiency estimate" |
| "Aday uygun mu değil mi karar verir" | "Önceden tanımlı kriterlere dayalı AI destekli kariyer hazırlık değerlendirmesi" |
| "LLM her şeye karar verir" | "LLM analizi; deterministik metrikler, konuşma/görüntü özellikleri ve yapılandırılmış skorlamayla birleştirilir" |
| "Literatürdeki ilk sistem" | "Taradığımız N çalışma içinde bu bileşenlerin tamamını uçtan uca birleştiren örnek bulamadık" (matrise dayalı) |

---

## 9. Açık sorular (ilerlemeden önce netleşmeli)

1. **Hedef kullanıcı dili:** Mülakat yalnızca İngilizce mi, Türkçe de var mı? (Skill matching, STT, pronunciation kapsamını ciddi etkiler. Öneri: MVP yalnızca İngilizce.)
2. **Hedef seviye:** Entry/Junior ile sınırlamak soru bankasını ve rubric'i küçültür.
3. **Azure/OpenAI hesapları ve bütçe:** Öğrenci kredisi/ücretsiz katman var mı? Kota hesabını P5/P1'den sonra yapın.
4. **Doğrulama verisi:** Kaç gönüllü, hangi onam süreci? Bu, bütün "akademik savunulabilirlik" iddiasının temeli.
5. **Dağıtım:** Demo yerel (Docker Compose) mi, bulutta mı? Kamera/mikrofon için HTTPS zorunlu (localhost hariç).
6. **Danışman beklentisi:** Rapor "sistem geliştirme" ağırlıklı mı, "araştırma/deney" ağırlıklı mı? (Doğrulama çalışmasının kapsamını belirler.)

---

## 10. İlk 7 günlük somut başlangıç listesi

1. Repo + klasör yapısı (`backend/`, `frontend/`, `research/` (okuma tabloları, prototipler), `prototypes/`, `docs/decisions/` (karar kayıtları)).
2. OpenAI hesabı → P1 (5 sentetik CV, Pydantic şema, structured output).
3. 10 sentetik/anonim CV topla; el ile etiketle (P3 için ground truth).
4. ESCO/O*NET indir, 5 rol için ilk şablon taslağı.
5. MediaPipe Tasks Vision JS "hello world" (Face + Pose + Hand, webcam) — sadece "çalışıyor mu" kontrolü.
6. Azure Speech hesabı + Python SDK ile **tek bir** serbest konuşma kaydı üzerinde Pronunciation Assessment çağrısı (ne dönüyor görmek için).
7. Her iki kişi, kendi alanında 5'er makale okuyup §6 tablosunu doldursun; ortak karar notları (ADR) başlat.
