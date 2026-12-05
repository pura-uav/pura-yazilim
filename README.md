# Pura İHA – Yazılım Birimi

Hacettepe Pura İHA takımının yazılım deposu. Hedef: **SUAS 2027** (1–4 Ekim 2027, Skyway / Tulsa) ve **TEKNOFEST Uluslararası İHA – serbest görev**.

Yazılım birimi kaptanı: Ahmet Talha Eker · Görüntü işleme teknik sorumlusu: Emre Nacar

---

## Sistem kabaca

| Taraf | Ne çalışıyor | Ne yapıyor |
|---|---|---|
| **Drone üstü** | Raspberry Pi 5 | Kamera, görüntü işleme (YOLO), uçuş kontrolcüsüyle yer arasında köprü |
| **Uçuş kontrolcüsü** | Cube Orange+ / PX4 | Drone'un "beyni": kalkış, iniş, rota takibi |
| **Yer** | Yer kontrol istasyonu (Python + PyQt5 + MAVSDK), WebODM | Görev verme, canlı telemetri, harita |

## Klasörler

| Klasör | Ne için | Kim yazar |
|---|---|---|
| `egitim/<isim>/` | Herkesin kendi alıştırma ve görev klasörü | Herkes **sadece kendi** klasörüne |
| `docs/kurulum/` | Kurulum notları: nerede takıldın, nasıl çözdün | Herkes kendi dosyasına (`isim.md`) |
| `goruntu-isleme/` | Hazır insan tespit modeli ve görüntü işleme dokümanları | Emre |
| `yki/` | Geçen yılın (SUAS 2026) yarışma yer istasyonu | Ahmet |

## Kurallar

1. **Herkes sadece kendi klasörüne yazar.** Böylece kimse kimsenin dosyasını ezmez.
2. **İşe her zaman `git pull` ile başla.**
3. **Büyük dosya repoya girmez:** fotoğraf setleri, videolar, zip, veri setleri Drive'da/WhatsApp'ta kalır. Sınır: GitHub 100 MB üstünü kabul etmez.
4. Görevle ilgili her şey **gruba** yazılır, özelden değil. Takılmak normal, sessiz kalmak sorun.
5. Kodu yapay zekaya yazdırabilirsin; ama **yazdırdığın kodu açıklayabilmen** beklenir.

## Günlük Git döngüsü

```bash
cd ~/pura-yazilim
git pull                       # başkalarının değişikliklerini al
# ... kodla, dene ...
git add .
git commit -m "isim: ne yaptım"
git push
```

Sık hatalar: `rejected ... fetch first` → önce `git pull` · `Permission denied (publickey)` → SSH anahtarı GitHub'a eklenmemiş · `Repository not found` → organizasyon daveti kabul edilmemiş.

## Simülasyon

```bash
# Yeni Gazebo (PX4 dokümanındaki varsayılan kurulum)
cd ~/PX4-Autopilot
make px4_sitl gz_x500

# Simülasyonu belirli bir konumda başlatmak için (ör. Hacettepe stadyumu)
PX4_HOME_LAT=39.87209 PX4_HOME_LON=32.73219 PX4_HOME_ALT=960 make px4_sitl gz_x500
```

Kodun simülasyona bağlanma adresi (MAVSDK): `udpin://0.0.0.0:14540`  
Not: Gazebo Classic kurulu bilgisayarlarda komut `make px4_sitl gazebo-classic`.

## Güncel görevler

| Kişi | Görev | Teslim |
|---|---|---|
| Bahattin | Mini yer istasyonu + UİHA serbest görev araştırması | 14 Aralık |
| Cevad | Haritalama: WebODM kurulumu, süre ölçümü, 45 dk hesabı | 21 Aralık |
| Eralp | Hazır modeli webcam'de canlı çalıştırma + FPS ölçümü | 14 Aralık |
| Irmak | Bağlantı scripti + veri seti raporu | 14 Aralık |
| Emre | Etiketleme aracı/kılavuzu + Pi 5'te canlı tespit | 14 Aralık |

Teslim = kod bu repoda + gruba ekran kaydı/özet.

## Başlangıç kaynakları

- MAVSDK-Python örnekleri: https://github.com/mavlink/MAVSDK-Python/tree/main/examples (`telemetry.py`, `takeoff_and_land.py`, `mission.py`)
- PX4 geliştirme ortamı: https://docs.px4.io → *Ubuntu Development Environment*
- Model kullanımı: [`goruntu-isleme/model_kullanimi.md`](goruntu-isleme/model_kullanimi.md)
- Veri seti ve eğitim: [`goruntu-isleme/veri_seti_ve_model_egitimi.md`](goruntu-isleme/veri_seti_ve_model_egitimi.md)
- WebODM: https://github.com/OpenDroneMap/WebODM
