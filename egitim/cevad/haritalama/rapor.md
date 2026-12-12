# WebODM Haritalama Performans ve Ölçeklenebilirlik Raporu

**Hazırlayan:** Cevad Selamzade  
**Veri Seti:** SUAS 2026 Son Uçuş Verisi — Skyway Range, Tulsa (`33` adet EXIF GPS etiketli fotoğraf + `cameras.json` kalibrasyon dosyası + `gecen_yil_harita.tif` referans ortofoto)

---

## 1. Test Sistemi Donanım ve Yazılım Özellikleri

| Bileşen | Özellik |
| :--- | :--- |
| **İşlemci (CPU)** | Intel(R) Core(TM) i5-14500HX (20 mantıksal çekirdek / thread) |
| **Bellek (RAM)** | 16 GB DDR5 |
| **Depolama** | NVMe SSD |
| **İşletim Sistemi** | Ubuntu 22.04.5 LTS |
| **Haritalama Ortamı** | Docker (`29.1.3`) üzerinde WebODM (`node-odm`) |

---

## 2. Temel Fotogrametri Kavramları Özeti

- **Fotogrametri ve Ortofoto:** Havadan belirli oranda üst üste binecek şekilde çekilmiş fotoğraflardaki ortak detay noktalarının (ağaç, yol çizgisi, zemin dokusu) eşleştirilip kamera açısı ve arazi eğiminden kaynaklı perspektif bozulmalarının düzeltilmesiyle elde edilen, her noktasında sabit ölçekli tek parça kuşbakışı haritaya **ortofoto** denir.
- **Örtüşme (Overlap — `%70` İleri / `%60` Yan):** Yazılımın ardışık kareleri birbirine doğru konum ve açıyla dikebilmesi için aynı yer noktasının birden fazla fotoğrafta görünmesi şarttır. `%70` ileri örtüşme uçuş doğrultusundaki her fotoğrafın bir önceki karenin `%70`'ini tekrar görmesini; `%60` yan örtüşme ise komşu paralel uçuş şeritlerinin `%60` ortak alan paylaşmasını ifade eder.
- **GSD (Ground Sampling Distance):** Haritadaki **1 pikselin yerde gerçekte kaç santimetreye** karşılık geldiğidir ($\text{GSD} = \frac{H \cdot p}{f}$). Uçuş irtifası ($H$) arttıkça 1 piksel yerde daha geniş bir alanı temsil eder (harita detayı azalır ama tek karede daha geniş alan taranır); irtifa düştükçe GSD küçülür ve harita netleşir.
- **EXIF GPS ve Kamera Kalibrasyonu (`cameras.json`):** Her fotoğrafın EXIF üst verisinde çekildiği anki enlem, boylam ve irtifa kayıtlıdır. WebODM, `matcher-neighbors: 12` ayarıyla tüm fotoğrafları rastgele birbiriyle denemek yerine EXIF GPS'e göre en yakın 12 komşu kareyi eşleştirerek süreyi ciddi biçimde kısaltır ve haritayı dünya koordinatlarına (`WGS 84 / UTM zone 14N`) oturtur. `cameras.json` ise lensin radyal/teğetsel bükülme katsayılarını (`brown` modeli: $k_1, k_2, k_3, p_1, p_2$) hazır vererek kenar yamulmalarını önler.

---

## 3. WebODM Denemeleri ve Ölçüm Tablosu (33 Fotoğraf)

Tüm denemelerde SUAS 2026 uçuşundan alınan **33 fotoğraf** ve `cameras.json` kalibrasyon dosyası kullanılmış; ortak taban ayarları olarak `camera-lens: brown`, `matcher-neighbors: 12`, `skip-3dmodel: true`, `skip-report: true` korunup her denemede tek bir parametrenin hız ve kaliteye etkisi ölçülmüştür.

| Deneme | Değiştirilen Parametre | Fotoğraf Sayısı | İşleme Süresi | Çıktı Boyutu (Piksel & GSD) | Kaplanan Net Alan | Kalite ve Sonuç Özeti |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Geçen Sene (`gecen_yil_harita.tif`)** | Yarışmada üretilen referans harita | 33 | > 1 dk | `8255 × 2627 px` (`3.43 cm/px`) | Tam alan (~19.100 m²) | Referans kıyaslama haritası (48.5 MB). |
| **Deneme 1 (Referans)** | `feature-quality: high`, `resize: -1` (Orijinal), `fast-orthophoto: açık` | 33 | **00:00:54** (54 sn) | `5681 × 1748 px` (`5.00 cm/px`) | **19.051 m²** | Tüm fotoğraflar eksiksiz birleşti, ağaç ve yol hatları temiz. **Hız/kalite dengesi en iyi ayar.** |
| **Deneme 2** | **`fast-orthophoto: kapalı`** (`high`, `resize: -1`) | 33 | **00:03:19** (199 sn) | `5847 × 1713 px` (`5.00 cm/px`) | **19.528 m²** | Yoğun nokta bulutu (MVS) hesaplandığı için süre **3,7 kat** uzadı; ağaç tepelerinde hafif 3B uzama (smearing) oluştu. |
| **Deneme 3** | **`feature-quality: medium`** (`resize: -1`, `fast-orthophoto: açık`) | 33 | **00:00:42** (42 sn) | `5367 × 1462 px` (`5.00 cm/px`) | **12.675 m²** | 12 sn hızlandı **ancak** düz çim dokusunda yeterli anahtar nokta çıkmadığı için üst sol şerit birleşemedi (**%33 alan kaybı**). |
| **Deneme 4** | **`resize: 1024 px`** (`high`, `fast-orthophoto: açık`) | 33 | **00:00:43** (43 sn) | `5178 × 1663 px` (`5.00 cm/px`) | **16.258 m²** | 11 sn hızlandı, genel geometri korundu fakat kenarlardan ~%15 daraldı ve yakın detaylarda belirgin bulanıklaşma oluştu. |

### WebODM Proje Paneli ve Ölçülen Süreler
![WebODM Denemeler Paneli](gorseller/webodm_denemeler_paneli.jpg)

### Haritanın Gerçek Uydu Görüntüsü (Skyway, Tulsa) Üzerine Oturması
![WebODM Tulsa Ortofoto](gorseller/webodm_tulsa_ortofoto.jpg)

---

## 4. Geçen Seneki Harita (`gecen_yil_harita.tif`) ile Görsel ve Teknik Kıyaslama

### Genel Kapsama Karşılaştırması
![Genel Harita Karşılaştırması](gorseller/harita_genel_karsilastirma.jpg)

### Aynı Merkez Bölgede Yakınlaştırılmış (Zoom) Netlik Kıyaslaması
![Yakın Detay Karşılaştırması](gorseller/harita_detay_karsilastirma.jpg)

### Temel Bulgular
1. **Piksel Ölçeği Farkı (`3.43 cm/px` vs `5.00 cm/px`):** Geçen seneki `gecen_yil_harita.tif` dosyası `8255 × 2627 px` (`3.43 cm/px`) iken Deneme 1 çıktısı `5681 × 1748 px` (`5.00 cm/px`) üretilmiştir. Bunun nedeni WebODM'de `orthophoto-resolution` varsayılan değerinin `5 cm/px` ile sınırlandırılmış olmasıdır. İstenirse `orthophoto-resolution: 2.75` verilerek kameranın doğal GSD çözünürlüğünde çıktı alınabilir; ancak `5 cm/px` bile yerdeki hedefleri ayırt etmek için oldukça nettir ve dosya boyutunu yarıya düşürür (`48.5 MB` -> `25.3 MB`).
2. **`feature-quality: medium` Riski (Deneme 3):** Yarışma sahaları çoğunlukla birbirine benzeyen çim ve toprak dokusundan oluştuğu için `feature-quality` değerini `medium` seviyesine çekmek sadece `12 saniye` kazandırırken haritanın `%33`'ünün kopmasına yol açmıştır. Yarışmada **kesinlikle `high` altında kullanılmamalıdır**.
3. **`fast-orthophoto` Etkisi (Deneme 1 vs Deneme 2):** `fast-orthophoto` kapatıldığında yoğun nokta bulutu ve DSM üretildiği için süre `54 saniyeden` `199 saniyeye` (**3,67 kat**) çıkmış, üstelik yakın detay görselinde görüldüğü üzere ağaç/çalı tepelerindeki yükseklik sıçramaları ortofotoda yaprak kenarlarının uzamasına (ghosting/smearing) sebep olmuştur. Düz yarışma arazisinde `fast-orthophoto: true` hem çok daha hızlı hem de daha temiz sonuç vermektedir.
4. **`resize: 1024` Etkisi (Deneme 4):** Fotoğrafları `1920 px` yerine `1024 px` genişliğe küçültmek süreyi `43 saniyeye` indirse de yerdeki küçük hedeflerin tespitinde kritik olan piksel keskinliğini düşürmektedir.

---

## 5. `200 m × 200 m` Alan İçin Fotoğraf Sayısı Hesabı ve 45 Dakika Değerlendirmesi

### Kamera ve Uçuş Parametreleri
- **Kamera:** The Imaging Source DFM 37UR0234-ML (`1920 × 1200` piksel, global shutter)
- **Piksel Boyutu ($p$):** $3.0\ \mu\text{m} = 0.003\text{ mm}$ $\rightarrow$ **Sensör Boyutu:** $5.76\text{ mm} \times 3.60\text{ mm}$
- **Lens Odak Uzaklığı ($f$):** $6.0\text{ mm}$
- **Uçuş İrtifası ($H$):** $55\text{ m}$ (Uçuş hızı: $6\text{ m/s}$)
- **Örtüşme Oranları:** `%70` ileri (forward), `%60` yan (side)

### Adım Adım Hesaplama

1. **Yer Örnekleme Mesafesi (GSD):**
   $$\text{GSD} = \frac{H \times p}{f} = \frac{55\text{ m} \times 0.003\text{ mm}}{6.0\text{ mm}} = 0.0275\text{ m/piksel} = \mathbf{2.75\text{ cm/piksel}}$$

2. **Tek Fotoğrafın Yerde Kapladığı Alan (Footprint):**
   - **Yatay Genişlik ($D_w$, şeride dik):** $1920 \times 0.0275\text{ m} = \mathbf{52.8\text{ m}}$
   - **Dikey Uzunluk ($D_h$, uçuş yönü):** $1200 \times 0.0275\text{ m} = \mathbf{33.0\text{ m}}$

3. **Fotoğraf Çekim Aralığı ve Şerit Aralığı:**
   - **İleri adım ($d_{\text{ileri}}$, `%70` örtüşme):** $33.0\text{ m} \times (1 - 0.70) = \mathbf{9.9\text{ m}}$ *(6 m/s hızda her $1.65$ saniyede 1 fotoğraf)*
   - **Yan şerit aralığı ($d_{\text{yan}}$, `%60` örtüşme):** $52.8\text{ m} \times (1 - 0.60) = \mathbf{21.12\text{ m}}$

4. **`200 m × 200 m` Alan İçin Gereken Şerit ve Fotoğraf Sayısı:**
   - **Paralel şerit sayısı:**
     $$N_{\text{şerit}} = \left\lceil \frac{200\text{ m}}{21.12\text{ m}} \right\rceil = \lceil 9.47 \rceil = \mathbf{10\text{ şerit}}$$
   - **Şerit başına fotoğraf sayısı (başlangıç ve bitiş kareleri dahil):**
     $$N_{\text{foto/şerit}} = \left\lceil \frac{200\text{ m}}{9.9\text{ m}} \right\rceil + 1 = 21 + 1 = \mathbf{22\text{ fotoğraf}}$$
   - **Toplam Fotoğraf Sayısı:**
     $$N_{\text{toplam}} = 10 \times 22 = \mathbf{220\text{ fotoğraf}}$$
     *(Not: İlk ve son şeritlerin alan sınırından yarım kare içeriden başladığı minimum sınır içi kurguda $\lceil (200-52.8)/21.12 \rceil + 1 = 8\text{ şerit}$ ve $\lceil (200-33)/9.9 \rceil + 1 = 18\text{ foto/şerit}$ ile teorik alt sınır **144 fotoğraf**tır; ancak kenar kaybı yaşanmaması için QGroundControl Survey planlamasında güvenli karşılık **~210–220 fotoğraf**tır.)*

---

### 45 Dakikalık Görev Süresine Sığıyor mu?

`33` fotoğraftan `220` fotoğrafa çıkıldığında kare sayısı **$6.67\text{ katına}$** çıkmaktadır. `matcher-neighbors: 12` parametresi aktif olduğu için eşleştirme karmaşıklığı karesel ($O(N^2)$) değil, yaklaşık doğrusal ($O(N)$) artmaktadır (birleştirme/kesim yüküyle birlikte `~1.2x` ek pay hesaba katılmıştır):

| Senaryo | Tahmini Uçuş + Aktarım Süresi | Tahmini WebODM Süresi (220 Foto) | Toplam Harita Teslim Süresi | 45 Dakika Değerlendirmesi |
| :--- | :---: | :---: | :---: | :--- |
| **Önerilen: Deneme 1 Ayarları** (`high` + `fast-orthophoto: açık`) | ~7 dk tarama uçuşu + ~3 dk iniş/veri aktarımı = **~10 dk** | $54\text{ sn} \times 6.67 \times 1.2 \approx$ **7 – 9 dk** | **~17 – 19 dakika** | **Çok rahat sığar.** Jüri teslimi ve olası tekrar uçuşu için ~25 dk güvenlik payı kalır. |
| **Riskli: Deneme 2 Ayarları** (`fast-orthophoto: kapalı`) | **~10 dk** | $199\text{ sn} \times 6.67 \times 1.25 \approx$ **27 – 30 dk** | **~37 – 40 dakika** | **Yüksek riskli.** Rüzgar, gecikme veya bağlantı kopması durumunda 45 dk sınırı aşılabilir. |

### Sonuç ve Yarışma Önerisi
Test edilen sistemde (`i5-14500HX`, `16 GB RAM`) **Deneme 1 (`feature-quality: high`, `resize-to: -1`, `fast-orthophoto: true`, `camera-lens: brown`, `matcher-neighbors: 12`, `skip-3dmodel: true`, `skip-report: true`, `cameras.json`)** ayarlarıyla `200 m × 200 m` alanın (~220 fotoğraf) haritası uçuş dahil **20 dakikanın altında** üretilebilmekte ve **45 dakikalık yarışma süresine güvenli biçimde sığmaktadır**.

---

## 6. Bonus: Ortofotonun Mini Yer İstasyonu (Leaflet) Haritasına Katman Olarak Eklenmesi

WebODM'den elde edilen ortofoto çıktısı kendi geliştirdiğimiz `egitim/cevad/mini_yki/` yer istasyonundaki **Leaflet** haritasına `L.imageOverlay` katmanı olarak entegre edilmiştir:
- Sol panele eklenen **`Ortofoto Yükle (.tif)`** butonu ile WebODM'den çıkan herhangi bir GeoTIFF (`odm_orthophoto.tif`) seçildiğinde, dosya başlığındaki `UTM -> WGS84` koordinat sınırları otomatik çözümlenerek gerçek dünya konumu üzerine katman olarak yerleştirilir.
- Sağ üst katman menüsünden **`WebODM Ortofoto Katmanı`** açılıp kapatılabilir, harita alt çubuğundaki **`Ortofotoya Git`** butonu ile doğrudan haritalanan bölgeye odaklanılıp üzerinde tıklayarak görev/navigasyon planlanabilir.
