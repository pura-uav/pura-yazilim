Eralp kurulum notları
Sistem: Ubuntu 22.04 (Windows ile Dual-Boot), Python 3.10.12
Simülasyon: PX4-Autopilot + Gazebo (cd ~/PX4-Autopilot && make px4_sitl gz_x500)
Python Ortamı: PX4'ün kullandığı sistem Python paketleriyle çakışmaması için repo dışında ~/iha-venv sanal ortamı açtım. Simülasyonu normal terminalde, Python kodlarını source ~/iha-venv/bin/activate ile çalıştırıyorum.
Takıldığım Yerler & Çözümler:
python3 -m venv ilk seferde çalışmadı → sudo apt install python3.10-venv kurarak çözdüm.
pip install mavsdk yaptığımda v4 (4.3.0) geldi ve klasik System() kullanımında TypeError aldım → pip install "mavsdk<4" ile v3 sürümüne dönerek çözdüm.
GitHub bağlantısı için ed25519 SSH anahtarı oluşturup hesabıma ekledim.