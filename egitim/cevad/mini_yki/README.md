# Mini Yer İstasyonu (Cevad)

PyQt5, MAVSDK ve Leaflet kullanılarak geliştirilmiş mini yer istasyonu.

## Dosya Yapısı

- `main.py` — Uygulamayı başlatan giriş dosyası.
- `arayuz.py` — `MiniYKI` ana pencere sınıfı (canlı telemetri etiketleri, görev seçici menü, kontrol butonları ve düzen).
- `gorevler.py` — Hazır görev şablonları (`Kare Devriye`, `Şerit Alan Tarama`, `Üçgen Keşif`, `Stadyum Çevre Turu`) ve özel rota tanımları.
- `yapay_ufuk.py` — `YapayUfukWidget` sınıfı (dairesel su terazisi / yapay ufuk ve pusula yön göstergesi).
- `drone_kontrolcu.py` — `DroneKontrolcu` arka plan sınıfı (`QThread` + `asyncio` ile MAVSDK haberleşmesi).
- `harita_paneli.py` ve `harita.html` — `HaritaPaneli` sınıfı (`QWebEngineView` üzerinde gerçek Leaflet uydu/sokak haritası, canlı rota izi ve haritaya tıklayarak navigasyon).

## Kurulum

```bash
pip install mavsdk PyQt5 PyQtWebEngine
```

## Çalıştırma

1. **1. Terminalde PX4 simülasyonunu başlatın (ör. Hacettepe Beytepe Stadyumu konumunda):**
   ```bash
   cd ~/PX4-Autopilot
   PX4_HOME_LAT=39.87209 PX4_HOME_LON=32.73219 PX4_HOME_ALT=960 make px4_sitl gz_x500
   ```

2. **2. Terminalde Mini Yer İstasyonu'nu çalıştırın:**
   ```bash
   cd egitim/cevad/mini_yki
   python3 main.py
   ```

## Kullanım

1. **Bağlan:** `udpin://0.0.0.0:14540` üzerinden simülasyondaki drone'a bağlanır; irtifa, batarya, GPS konumu ve uçuş modu canlı güncellenir, harita otomatik olarak drone'un konumuna odaklanır.
2. **ARM / Kalk:** Motorlara güç verir ve drone'u 5 metre irtifaya otonom kaldırır.
3. **Görev Seçimi ve Seçili Görevi Başlat:** Açılır menüden hazır bir görev (`Kare Devriye`, `Şerit Alan Tarama`, `Üçgen Keşif`, `Stadyum Çevre Turu`) seçilerek haritada önizlenir veya haritaya **sağ tıklanarak** özel görev noktaları dizilir. **Seçili Görevi Başlat** butonuna basıldığında seçili rota uçurulur ve başlangıç noktasına dönülür.
4. **Haritadan Navigasyon:** Harita üzerinde herhangi bir noktaya sol tıklandığında drone `goto_location` ile o koordinata yönlendirilir. Sağ üst köşeden **Uydu Görünümü / Sokak Haritası / WebODM Ortofoto Katmanı** değiştirilebilir.
5. **İn:** Drone'u bulunduğu konuma otonom indirir.
6. **Ortofoto Yükle (.tif):** WebODM'den üretilen GeoTIFF (`odm_orthophoto.tif`) haritasının UTM/WGS84 koordinatlarını okuyarak Leaflet üzerine kuşbakışı harita katmanı olarak bindirir.
