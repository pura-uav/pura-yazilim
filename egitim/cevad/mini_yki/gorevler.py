import math


def _kalp_rotasi_olustur(nokta_sayisi=16, olcek=1.85):
    """Parametrik kalp denklemi ile başlangıç noktasından (üst çukurdan) başlayıp biten kalp rotası üretir."""
    noktalar = []
    for i in range(1, nokta_sayisi + 1):
        t = (2.0 * math.pi * i) / nokta_sayisi
        dogu = 16.0 * (math.sin(t) ** 3)
        kuzey = (
            13.0 * math.cos(t)
            - 5.0 * math.cos(2.0 * t)
            - 2.0 * math.cos(3.0 * t)
            - math.cos(4.0 * t)
            - 5.0
        )
        noktalar.append((round(kuzey * olcek, 2), round(dogu * olcek, 2)))
    return noktalar


# Görev şablonları başlangıç noktasına göre (kuzey_metre, dogu_metre) cinsinden tanımlanır.
HAZIR_GOREVLER = {
    "Kare Devriye (4 Nokta)": [
        (35.0, 0.0),
        (35.0, 35.0),
        (0.0, 35.0),
        (0.0, 0.0),
    ],
    "Kalp Çizimi (16 Nokta)": _kalp_rotasi_olustur(),
    "Şerit Alan Tarama / Haritalama (6 Nokta)": [
        (42.0, -24.0),
        (-42.0, -24.0),
        (-42.0, 0.0),
        (42.0, 0.0),
        (42.0, 24.0),
        (-42.0, 24.0),
    ],
    "Üçgen Keşif (3 Nokta)": [
        (45.0, 0.0),
        (-25.0, 38.0),
        (-25.0, -38.0),
    ],
    "Stadyum Çevre Turu (6 Nokta)": [
        (45.0, -22.0),
        (45.0, 22.0),
        (0.0, 30.0),
        (-45.0, 22.0),
        (-45.0, -22.0),
        (0.0, -30.0),
    ],
}

OZEL_ROTA_ADI = "Haritadan Özel Rota (Sağ Tıkla)"


def metre_listesini_gps_yap(merkez_enlem, merkez_boylam, metre_listesi):
    """(kuzey_m, dogu_m) listesini gerçek (enlem, boylam) koordinat listesine çevirir."""
    sonuc = []
    boy_olcek = 111111.0 * math.cos(math.radians(merkez_enlem))
    for kuzey_m, dogu_m in metre_listesi:
        lat = merkez_enlem + (kuzey_m / 111111.0)
        lon = merkez_boylam + (dogu_m / boy_olcek)
        sonuc.append((lat, lon))
    return sonuc
