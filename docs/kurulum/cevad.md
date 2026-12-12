# Cevad Selamzade — Kurulum Notları

**Sistem:** Ubuntu 22.04.5 LTS | Intel Core i5-14500HX | 16 GB RAM

---

## 1. Python, MAVSDK ve PyQt5 (Mini Yer İstasyonu)

Mini yer istasyonu arayüzü, canlı Leaflet harita paneli ve GeoTIFF ortofoto okuma desteği için kurulan paketler:

```bash
pip install mavsdk PyQt5 PyQtWebEngine Pillow
```

---

## 2. PX4 Autopilot ve Gazebo Harmonic (`gz_x500`) Simülasyonu

`~/PX4-Autopilot` dizini içerisinden Gazebo simülasyonunu başlatma:

```bash
cd ~/PX4-Autopilot
make px4_sitl gz_x500
```

Simülasyonu özel bir başlangıç koordinatında (örneğin Hacettepe Beytepe Stadyumu) başlatmak için:

```bash
cd ~/PX4-Autopilot
PX4_HOME_LAT=39.87209 PX4_HOME_LON=32.73219 PX4_HOME_ALT=960 make px4_sitl gz_x500
```

> **Not:** Gazebo penceresini `X` ile kapatmak yerine PX4 terminalinde `Ctrl + C` ile kapatmak gerekir. Arka planda asılı kalan süreçleri temizlemek için: `pkill -f "gz sim" ; pkill -9 px4`.

---

## 3. Docker ve WebODM (Haritalama / Ortofoto Üretimi)

### Docker ve Compose v2 Kurulumu
```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

### WebODM Kurulumu ve Çalıştırma
```bash
cd ~
git clone https://github.com/OpenDroneMap/WebODM --config core.autocrlf=input --depth 1
cd ~/WebODM
./webodm.sh start
```

- Arayüz adresi: `http://localhost:8000`
- Durdurmak için: `./webodm.sh stop`
