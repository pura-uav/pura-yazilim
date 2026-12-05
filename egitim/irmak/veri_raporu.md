# Havadan İnsan ve Nesne Tespiti — Veri Seti Araştırma Raporu

**Hazırlayan:** Irmak  
**Alan:** Drone Üstü — Veri ve Etiketleme  
**Tarih:** 5 Aralık 2026 (Teslim: 14 Aralık)  
**Görev Hedefi:** Bu yıl sahada drone ile arayacağımız **"yerde bir manken ve yanında bir valiz"** senaryosuna en uygun açık kaynaklı, havadan çekilmiş hazır veri setlerini incelemek ve en uygun 3 seti raporlamak.

---

## Hızlı Karşılaştırma Özeti

| Veri Seti | Görüntü Sayısı | Çekim Yüksekliği | Etiketli Sınıflar | YOLO Formatı | Lisans | Senaryomuza Uygunluk |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. SARD** *(Seçilen)* | 1.981 kare (6.532 etiket) | 5 m – 50 m | 1 sınıf (`person` / `Human`) | Hazır (Roboflow / Kaggle / GitHub) | Akademik (IEEE) / CC BY 4.0 (Roboflow) | **Çok Yüksek** (yerde yatan/oturan insan, arazi koşulları) |
| **2. Manipal-UAV-Person** *(Seçilen)* | 13.462 kare (153.112 etiket) | 10 m – 50 m (10/20/30/40/50 m) | 1 sınıf (`Person`) | COCO JSON & TXT (kolay dönüşüm) | Yalnızca Akademik / Araştırma (ticari değil) | **Yüksek** (yüksek irtifa küçük hedef ölçeği ve çantalı kişiler) |
| **3. VisDrone2019-DET** *(Seçilen)* | 8.629 statik kare | ~10 m – 100+ m | 10 sınıf (`pedestrian`, `person`, araçlar) | Özel TXT (Ultralytics `VisDrone.yaml` hazır) | CC BY-NC-SA 3.0 (ticari değil) | **Orta** (şehir/trafik odaklı ama yüksekten küçük insan ölçeği güçlü) |
| *Ek: HERIDAL* | 1.677 kare (`4000×3000`) | ~50 m (1 px ≈ 2 cm GSD) | 1 sınıf (`person`) | VOC / COCO / YOLO (Roboflow hazır) | CC BY 3.0 / CC BY 4.0 | **Çok Yüksek** (tam tepeden yerde yatan insan; valiz sınıfı yok) |
| *Ek: SUAS 2025 Targets* | 5.398 kare | ~45 m – 120 m (SUAS) | 15 sınıf (**`Person-Mannequin`**, **`Suitcase`**, araçlar vb.) | Roboflow'dan doğrudan YOLO export | CC BY 4.0 | **Doğrudan Uyumlu** (hem manken hem valiz sınıfını içeriyor) |

---

## 1. SARD (Search and Rescue Image Dataset for Person Detection)

* **Kaynaklar:**
  * Orijinal Akademik Yayın (IEEE Dataport): [Search and Rescue Image Dataset for Person Detection (DOI: 10.21227/ahxm-k331)](https://doi.org/10.21227/ahxm-k331) *(Saša Sambolek ve Marina Ivašić-Kos, 2021)*
  * Roboflow Universe (YOLO): [animesh-shastry/sard_yolo](https://universe.roboflow.com/animesh-shastry/sard_yolo) / [datasets-pdabr/sard-8xjhy](https://universe.roboflow.com/datasets-pdabr/sard-8xjhy)
  * GitHub Yedek/Örnek Depo: [elijahtwalker/AeroVista (`data/sard_yolo`)](https://github.com/elijahtwalker/AeroVista)
* **Görüntü Sayısı:** **1.981** adet RGB kare (`1920 × 1080` piksel). Bu karelerde toplam **6.532** etiketli insan örneği yer alıyor. `sard_yolo` bölünmesi: **1.387** eğitim (train), **396** doğrulama (valid), **198** test.
* **Çekim Yüksekliği:** Drone ile yerden **5 metre – 50 metre** arası yüksekliklerden, dağlık, ormanlık ve kırsal açık arazide çekilmiş.
* **Etiketli Sınıflar:** Ana sette **1 sınıf** (`person` / `Human`). *(Not: Kaggle'da `SARD 2` adıyla paylaşılan türevinde `Standing`, `Lying`, `Running`, `Seated` gibi duruş/eylem sınıfları da mevcut.)*
* **Format:** Orijinal set PascalVOC formatında yayımlanmış; ancak Roboflow Universe (`sard_yolo`), Kaggle ve GitHub üzerinde **doğrudan YOLO formatında (`.txt`)** ve COCO JSON olarak hazır bulunuyor.
* **Lisans:** Orijinal IEEE Dataport paylaşımı akademik/araştırma kullanımına açık; Roboflow Universe üzerindeki türevler **CC BY 4.0** (atıf şartıyla ücretsiz kullanım) ve Kaggle sürümleri açık lisanslarla paylaşılıyor. Yarışma ve eğitim projemiz için kullanım izni **var**.
* **3 Örnek Kare:**

| Kare 1 — Orman içi toprak yolda yaya | Kare 2 — Yüksek otların arasında gizlenen kişiler | Kare 3 — Ağaçlık alanda oturan/yatan kişiler |
| :---: | :---: | :---: |
| ![SARD örnek 1](./ornek_kareler/sard_1.jpg) | ![SARD örnek 2](./ornek_kareler/sard_2.jpg) | ![SARD örnek 3](./ornek_kareler/sard_3.jpg) |

* **Uygunluk Yorumu:**  
  Bizim senaryomuza **en yakın arama-kurtarma (SAR) setlerinden biri**. Yerden 5–50 m irtifadan çekildiği için hem drone kamera açısı hem de insan boyutları saha uçuşlarımıza çok benziyor. En büyük artısı, insanların sadece ayakta yürürken değil **çimen/çalı arasında yatarken ve otururken** de çekilmiş olması — bu durum yerde yatan bir mankeni tanıma performansını ciddi şekilde güçlendirir. **Eksik yanı:** İçinde **valiz/çanta** sınıfı etiketlenmemiş. Bu yüzden insan/manken tespiti için temel veri seti olarak kullanılıp yanına valiz/nesne içeren bir set (ve kendi etiketleyeceğimiz görüntüler) eklenmeli.

---

## 2. Manipal-UAV-Person Dataset

* **Kaynak:** [Akshathakrbhat/Manipal-UAV-Person-Dataset (GitHub)](https://github.com/Akshathakrbhat/Manipal-UAV-Person-Dataset)
* **Görüntü Sayısı:** **13.462** kare (`1280 × 720` piksel, 33 videodan örneklenmiş) ve toplam **153.112** etiketli insan örneği. *(Repoda herkese açık `Test Samples/` klasöründe 49 test karesi doğrudan erişilebilir durumda.)*
* **Çekim Yüksekliği:** Kontrollü irtifa basamaklarıyla **10 m, 20 m, 30 m, 40 m ve 50 m** yüksekliklerden çekilmiş. Ayrıca düşük ışık (`lowlight`) koşulları da dahil edilmiş.
* **Etiketli Sınıflar:** **1 sınıf** (`Person`).
* **Format:** Etiketler train/val/test ayrımlarıyla **COCO (`.json`)** ve **`.txt`** formatlarında sunuluyor. Doğrudan YOLO formatında değil ama COCO'dan YOLO'ya dönüştürmek tek bir Python/Roboflow adımıyla kolayca yapılabiliyor.
* **Lisans:** **Yalnızca akademik, eğitim ve araştırma amaçlı** kullanım izni var; ticari kullanım yasak. Tam veri setini indirmek için GitHub reposundaki erişim formunun doldurulması gerekiyor. Okul/eğitim ve yarışma Ar-Ge çalışmamız için kullanılabilir.
* **3 Örnek Kare (Farklı İrtifalar: 10 m, 30 m, 50 m):**

| Kare 1 — 10 m yükseklik (sırt çantalı yayalar) | Kare 2 — 30 m yükseklik (açık alan ve yollar) | Kare 3 — 50 m yükseklik (çim saha ve küçük hedefler) |
| :---: | :---: | :---: |
| ![Manipal 10m](./ornek_kareler/manipal_10m.png) | ![Manipal 30m](./ornek_kareler/manipal_30m.png) | ![Manipal 50m](./ornek_kareler/manipal_50m.png) |

* **Uygunluk Yorumu:**  
  Özellikle **10 m'den 50 m'ye kadar yükseklik arttıkça insanın görüntüde nasıl küçüldüğünü** modele öğretmek için çok değerli bir set. Örnek karelerde de görüldüğü gibi 50 m seviyesinde sahadaki insanlar birkaç düzine piksele düşüyor; bu da *"50 metre yukarıdan bakınca minicik görünen hedef"* problemimizi doğrudan hedefliyor. **Eksik yanları:** İki dezavantajı var: (1) Ortam daha çok kampüs/yol/saha (kırsal arama-kurtarma değil) ve kişiler genelde ayakta; (2) valiz sınıfı yok ve tam veri seti için form doldurma adımı gerekiyor.

---

## 3. VisDrone2019-DET

* **Kaynaklar:**
  * Resmi Depo: [VisDrone/VisDrone-Dataset (GitHub)](https://github.com/VisDrone/VisDrone-Dataset)
  * Hugging Face Aynası: [Voxel51/VisDrone2019-DET](https://huggingface.co/datasets/Voxel51/VisDrone2019-DET)
  * Roboflow Universe: [uogolanrewaju/visdrone2019-det](https://universe.roboflow.com/uogolanrewaju/visdrone2019-det)
* **Görüntü Sayısı:** Toplam **8.629** statik havadan görüntü (**6.471** train, **548** validation, **1.610** test-dev; ayrıca yarışma değerlendirmesi için **1.580** test-challenge). Çözünürlükler `1360 × 768` ile `2000 × 1500` piksel aralığında değişiyor.
* **Çekim Yüksekliği:** Tüketici sınıfı drone'larla (DJI Mavic/Phantom vb.) **çoklu uçuş yüksekliklerinden** (onlarca metreden **100+ metreye** kadar) ve hem tepeden (nadir) hem eğik (oblique) açılardan çekilmiş.
* **Etiketli Sınıflar (10 sınıf):** `pedestrian`, `person`, `bicycle`, `car`, `van`, `truck`, `tricycle`, `awning-tricycle`, `bus`, `motor`.
* **Format:** Orijinal etiketler özel `.txt` yapısında (`[left, top, width, height, score, object_category, truncation, occlusion]`); ancak **Ultralytics YOLO** içinde hazır `VisDrone.yaml` desteği bulunduğu için tek komutla YOLO formatına otomatik dönüştürülüp eğitilebiliyor. Roboflow üzerinde de YOLO export mevcut.
* **Lisans:** **CC BY-NC-SA 3.0** (Tianjin Üniversitesi AISKYEYE ekibine atıf ve aynı lisans şartıyla **ticari olmayan** araştırma/eğitim amaçlı serbest). Kullanmamıza izin **var**.
* **3 Örnek Kare:**

| Kare 1 — Cadde ve kaldırımda küçük yayalar | Kare 2 — Kavşak ve yoğun trafik | Kare 3 — Yüksekten meydan ve kalabalık |
| :---: | :---: | :---: |
| ![VisDrone örnek 1](./ornek_kareler/visdrone_1.jpg) | ![VisDrone örnek 2](./ornek_kareler/visdrone_2.jpg) | ![VisDrone örnek 3](./ornek_kareler/visdrone_3.jpg) |

* **Uygunluk Yorumu:**  
  Havadan küçük nesne tespiti (small object detection) alanında en bilinen standart benchmark olduğu için özellikle **omurga (backbone) ön-eğitimi** açısından çok güçlü. Fakat bizim görevimize doğrudan uygunluğu **orta** düzeyde: görüntüler Çin'deki kalabalık şehir caddelerinden çekilmiş ve yoğun trafik/araç kalabalığı içeriyor; bizim senaryomuz ise açık/kırsal alanda **yerde tek bir manken ve yanında bir valiz**. Ayrıca `person` ve `pedestrian` sınıfları ayakta/oturan şehir içi insanlara odaklanıyor, yerde yatan manken veya valiz yok.

---

## Ek İncelenen Önemli Setler (HERIDAL ve SUAS 2025 Targets)

Araştırma sırasında iki kritik veri seti daha tespit edildi. Doğrudan otomatik indirmeye kapalı oldukları (sunucu/erişim engeli nedeniyle) için ana 3 setlik tabloya ek olarak buraya özellikle not düşüyorum:

### A. HERIDAL (Human Detection in Aerial Imagery)
* **Bilgiler:** **1.677** adet yüksek çözünürlüklü görüntü (`4000 × 3000` px; 1.583 train + 101 test), ~**50 m** uçuş yüksekliği (1 piksel ≈ 2 cm GSD; insan tüm karenin yalnızca **%0.1–%0.2**'sini kaplar), **1 sınıf** (`person`), **CC BY 3.0 / CC BY 4.0** lisansı, Roboflow Universe (`heridal-lrbkc`, `heridal-t428z`) üzerinde **YOLO formatında** hazır.
* **Neden Önemli?** Akdeniz/kırsal bitki örtüsü üzerinde **tam tepeden (90° nadir) yerde yatan insan** görüntüleri içerdiği için bizim manken senaryomuza görsel olarak en çok benzeyen akademik setlerden biridir. *(Not: Resmi üniversite sunucusu `ipsar.fesb.unist.hr` bağlantı sıfırlaması verdiği ve Zenodo aynası HTTP 403 döndüğü için veri setinin tam arşivi Roboflow Universe üzerinden API anahtarıyla indirilmelidir. Aşağıda `Accenture/AIR` resmi deposundan alınan 1 adet doğrulanmış HERIDAL örnek karesi yer almaktadır.)*

![HERIDAL örnek kare — Tepeden yerde yatan kişi](./ornek_kareler/heridal_ornek.png)

### B. SUAS 2025 Targets (Roboflow Universe — Bearcopter)
* **Adres:** `https://universe.roboflow.com/bearcopter-2nejg/suas-2025-targets-no-polygons`
* **Bilgiler:** **5.398** görüntü, SUAS otonom drone yarışması irtifalarından (~45–120 m / 150–400 ft AGL) çekilmiş havadan hedef görüntüleri, **CC BY 4.0** lisansı, Roboflow üzerinden **doğrudan YOLOv8/YOLOv5 formatında** indirilebilir.
* **Neden Altın Değerinde?** **15 sınıfı arasında doğrudan bizim görevimizdeki iki nesne de var:** **`Person-Mannequin`** ve **`Suitcase`**! *(Diğer sınıflar: `Car`, `Bus`, `Motorcycle`, `Boat`, `Airplane`, `Umbrella`, `Snowboard`, `Baseball-Bat`, `Bed-Mattress`, `Skis`, `Sports-Ball`, `Stop-Sign`, `Tennis-Racket`.)*
* **Not:** Roboflow Universe sayfası tarayıcı/API anahtarı olmadan otomatik indirmeye 403 verdiği için bu rapora örnek kare indirilemedi; ancak kendi model eğitimimiz başlamadan önce Roboflow hesabıyla girilip mutlaka incelenmeli ve `Person-Mannequin` + `Suitcase` sınıfları filtrelenerek çekilmelidir.

---

## Genel Değerlendirme ve Sonraki Adım Önerisi

1. **Tek bir hazır set tek başına %100 yeterli değil:** Klasik arama-kurtarma setlerinde (**SARD**, **HERIDAL**) insan/yerde yatan kişi var ama **valiz yok**; şehir içi drone setinde (**VisDrone**) ise açık arazi ve manken yok.
2. **En mantıklı veri stratejisi:**
   * **Manken / yerde yatan insan** tespiti için **SARD** (+ Roboflow'dan **HERIDAL**) ile başlangıç veri tabanı kurulmalı.
   * **Manken + Valiz** ikilisini doğrudan yakalamak için Roboflow Universe'ten **SUAS 2025 Targets** setindeki **`Person-Mannequin`** ve **`Suitcase`** sınıfları çekilmeli.
   * Son olarak, raporda da belirtilen **geçen yılın uçuşlarından elimizdeki 2.000+ kendi fotoğrafımız** Emre'nin göstereceği araçla etiketlenip bu hazır setlerle birleştirildiğinde sahadaki gerçek kamera, yükseklik ve zemin dokusuna tam uyumlu bir YOLO modeli elde edeceğiz.
