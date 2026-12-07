# Eralp — Eğitim Görevleri

## 1. MAVSDK Bağlantı Scripti (`baglanti_scripti.py`)
PX4 SITL + Gazebo açıkken:
```bash
source ~/iha-venv/bin/activate
cd ~/pura-yazilim
python egitim/eralp/baglanti_scripti.py
```

## 2. Webcam Canlı İnsan Tespiti (`webcam_tespit.py`)

### Nasıl Çalıştırılır?
```bash
source ~/iha-venv/bin/activate
cd ~/pura-yazilim
pip install ultralytics
python egitim/eralp/webcam_tespit.py
```
- Çıkmak için görüntü penceresinde **`q`** tuşuna basın.
- Model yalnızca insan sınıfını (`classes=[0]`) ve güven eşiği `conf=0.5` üzerindeki tespitleri gösterir.

### FPS ve Çıkarım Süresi Deneyleri (`yolo26n_human.pt`)
*Test ortamı: Ubuntu 22.04, NVIDIA GeForce RTX 5070 (GPU) & Laptop CPU, dahili webcam (model olmadan ~19–20 FPS tavanı).*

| Giriş Boyutu (`imgsz`) | Cihaz | Ekrandaki FPS | Çıkarım Süresi (Inference) | Gözlem |
| --- | --- | --- | --- | --- |
| `640` | GPU (RTX 5070) | ~20 FPS | `8.8 ms` | En akıcı ve kararlı tespit |
| `320` | GPU (RTX 5070) | ~20 FPS | `9.9 ms` | Düşük çözünürlükte tespit kutusu daha az kararlı |
| `640` | CPU | ~20 FPS | `43.8 ms` | Kameranın 50 ms sınırına dayanıyor, CPU yükü belirgin |
| `320` | CPU | ~20 FPS | `19.2 ms` | CPU'da `640`'a göre **~2.3x daha hızlı** çıkarım |

**Özet Gözlem:** Tüm testlerde çıkarım süresi kameranın ~50 ms'lik kare aralığının (~20 FPS) altında kaldığı için ekrandaki FPS kamera donanımıyla sınırlanmıştır. Ancak saf çıkarım sürelerine bakıldığında CPU üzerinde `imgsz=640`'tan `320`'ye düşürmek modeli 2 katından fazla hızlandırmıştır; Raspberry Pi 5 gibi GPU'suz bir kartta bu fark doğrudan FPS artışı olarak yansıyacaktır.