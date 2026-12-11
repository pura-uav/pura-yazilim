# Veri setleri ve model planı

Görüntü işlemede kullanacağımız veri setlerinin linkleri ve aldığımız kararlar burada. Yeni bir set bulan buraya ekler.

**Önemli:** Veri setlerinin kendisini (fotoğraflar, etiketler, zip dosyaları) GitHub'a yüklemiyoruz. Burada sadece linkler, ayarlar ve kodlar duruyor. Veri herkesin kendi bilgisayarında kalıyor.

## Neyi arıyoruz

SUAS 2027 primer'ına göre:

- **Kayıp yürüyüşçü:** manken. Gömlek rengi ve pantolon rengi raporlanacak.
- **Mankenin yanındaki valiz.** Valizin rengi de raporlanacak.

El kitabı (handbook) henüz yayınlanmadı. Mankenin ayakta mı yoksa yerde yatar halde mi olacağı belli değil. El kitabı çıkınca bu dosya güncellenecek.

## Kararlar

- **Tek model, 2 sınıf.** `0: insan`, `1: valiz`. Pi 5'te birden fazla model çalıştırmamak için ikisi aynı modelde olacak.
- **Model:** YOLOv8n. Pi 5'te ve ileride AI HAT (Hailo) kullanırsak en sorunsuz çalışan seçenek bu. Pi 5'e kurulunca Eralp'in FPS scriptiyle ölçüp kararı kesinleştireceğiz.
- **v0:** sadece insan.
- **v1:** insan ve valiz birlikte. Valizi sonradan ayrı eğitirsek model insanı unutabiliyor. Bu yüzden v1 iki sınıfla sıfırdan, birlikte eğitilecek.
- **Renk tespiti için ayrı bir veri seti kullanılmayacak.** Tespit kutusu kırpılacak ve üst ve alt yarıya bölünecek. Gömlek ve pantolon renkleri OpenCV ile HSV uzayında baskın renk bulunarak çıkarılacak.

## Veri setleri

| Set | Link | İçerik | Ne için | Lisans |
|---|---|---|---|---|
| SARD | [Roboflow](https://universe.roboflow.com/animesh-shastry/sard_yolo) · [IEEE](https://doi.org/10.21227/ahxm-k331) | Yaklaşık 2 bin kare, 5–50 m yükseklikten insanlar | insan | CC BY 4.0 |
| HERIDAL | [Roboflow](https://universe.roboflow.com/new-workspace-qsuag/heridal-t428z) | Yaklaşık 1.500 kare, ~50 m yükseklikten doğada insanlar | insan | CC BY 4.0 |
| SUAS 2025 Targets | [Roboflow](https://universe.roboflow.com/bearcopter-2nejg/suas-2025-targets-no-polygons) | 5.398 kare, 15 sınıf | sadece `Person-Mannequin` ve `Suitcase` sınıfları alınacak | CC BY 4.0 |
| SUAS Targets Final | [Roboflow](https://universe.roboflow.com/alltogether/suas_targets_final) | 2.932 kare; sınıflar `Standing`, `Target`, `Sleeping` | insan (ayakta ve yatan). Sınıfların ne anlama geldiği kullanmadan önce kontrol edilecek | CC BY 4.0 |
| digonta55 SUAS | [Roboflow](https://universe.roboflow.com/digonta55/suas-wy7a7) | 39 kare, çadır ve manken | çok az kare var, sadece test için | — |
| Manipal UAV Person | [GitHub](https://github.com/Akshathakrbhat/Manipal-UAV-Person-Dataset) | 10, 30 ve 50 m yükseklikten insanlar | insan. Etiketler COCO formatında, YOLO formatına çevrilmesi gerekiyor | repoya bakılacak |
| VisDrone | [GitHub](https://github.com/VisDrone/VisDrone-Dataset) · [Roboflow](https://universe.roboflow.com/uogolanrewaju/visdrone2019-det) | Şehir içinde, eğik açıyla çekilmiş, çok sınıflı | isteğe bağlı, sadece insan sınıfları alınabilir | repoya bakılacak |

Setlerin karşılaştırmalı ayrıntısı Irmak'ın raporunda: [`egitim/irmak/veri_raporu.md`](../egitim/irmak/veri_raporu.md)

### Kendi fotoğraflarımız

- **Yarışmada çektiğimiz 33 fotoğraf.** İçlerinde insan yok. Modelin boş arazide yanlış alarm verip vermediğini test etmek için kullanılacak.
- **Labdaki manken ve bir valiz.** Yüksekten çekim yapılacak, plan aşamasında.
- **Drone uçmaya başlayınca** gerçek yükseklikten kendi veri setimizi çekeceğiz.

## Klasör düzeni

Her set kendi klasöründe duruyor. Setleri birleştirmek için `data.yaml` kullanılıyor. Bu düzen her bilgisayarda yerel olarak kuruluyor ve GitHub'a yüklenmiyor:

```
veri/
├── insan/
│   ├── sard/
│   ├── heridal/
│   └── manipal/
└── valiz/
    └── suas2025/
```

Her setin kendi sınıf numaraları var. Eğitimden önce bunlar bizim numaralarımıza çevrilecek: insan için `0`, valiz için `1`.

## Kim ne yapıyor

| Kim | İş | Tarih |
|---|---|---|
| Irmak | Veri setlerini indirip insan ve valiz klasörlerine ayırmak, sınıf numaralarını çevirmek | 21 Aralık |
| Emre | v0 insan modelini eğitmek | 28 Aralık |
| Eralp | Modelleri yukarıdan çekilmiş fotoğraflarla test etmek (SARD, HERIDAL, Manipal ve 33 yarışma fotoğrafı) | 28 Aralık |
| Eralp | Renk tespiti | Testlerden sonra |
| Emre | v1 modeli (insan ve valiz) | Veri hazır olunca |
