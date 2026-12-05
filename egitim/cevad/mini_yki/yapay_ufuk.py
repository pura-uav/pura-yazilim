from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import (
    QPainter,
    QColor,
    QPen,
    QBrush,
    QFont,
    QPainterPath,
    QLinearGradient,
    QPolygonF,
)
from PyQt5.QtWidgets import QWidget


class YapayUfukWidget(QWidget):
    """Drone'un sağa-sola yatışını (Roll), öne-arkaya eğimini (Pitch) ve yönünü (Yaw) gösteren dairesel su terazisi / yapay ufuk göstergesi."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(250, 210)
        self.roll = 0.0   # Sağa-sola yatış (derece)
        self.pitch = 0.0  # Öne-arkaya eğim (derece)
        self.yaw = 0.0    # Pusula yönü (derece)

    def acilari_guncelle(self, roll, pitch, yaw):
        self.roll = roll
        self.pitch = pitch
        self.yaw = yaw % 360.0
        self.update()

    def paintEvent(self, event):
        cizici = QPainter(self)
        cizici.setRenderHint(QPainter.Antialiasing)

        merkez_x = self.width() / 2.0
        merkez_y = 92.0
        dis_yaricap = 82.0
        ic_yaricap = 64.0

        # 1. Dış Pusula Halkası Arka Planı
        cizici.setPen(QPen(QColor(58, 68, 82), 2))
        cizici.setBrush(QBrush(QColor(24, 29, 36)))
        cizici.drawEllipse(QPointF(merkez_x, merkez_y), dis_yaricap, dis_yaricap)

        # 2. Dönen Pusula Yönleri (K, D, G, B - Yaw açısına göre döner)
        cizici.save()
        cizici.translate(merkez_x, merkez_y)
        cizici.rotate(-self.yaw)

        cizici.setFont(QFont("Sans", 8, QFont.Bold))
        yonler = [(0, "K", QColor(248, 113, 113)), (90, "D", QColor(203, 213, 225)),
                  (180, "G", QColor(203, 213, 225)), (270, "B", QColor(203, 213, 225))]
        for aci, harf, renk in yonler:
            cizici.save()
            cizici.rotate(aci)
            cizici.setPen(renk)
            cizici.drawText(QRectF(-10, -dis_yaricap + 2, 20, 16), Qt.AlignCenter, harf)
            cizici.restore()

        # Ara derece çizgileri (her 30 derecede bir)
        cizici.setPen(QPen(QColor(100, 116, 139), 1))
        for aci in range(0, 360, 30):
            if aci % 90 != 0:
                cizici.save()
                cizici.rotate(aci)
                cizici.drawLine(0, int(-dis_yaricap + 4), 0, int(-dis_yaricap + 10))
                cizici.restore()
        cizici.restore()

        # 3. İç Daire: Gökyüzü + Yeryüzü (Su Terazisi / Yapay Ufuk)
        cizici.save()
        daire_maskesi = QPainterPath()
        daire_maskesi.addEllipse(QPointF(merkez_x, merkez_y), ic_yaricap, ic_yaricap)
        cizici.setClipPath(daire_maskesi)

        cizici.translate(merkez_x, merkez_y)
        cizici.rotate(-self.roll)

        # Pitch kayması (her 1 derece için 1.8 piksel)
        pitch_kayma = max(min(self.pitch * 1.8, 55.0), -55.0)

        # Gökyüzü (Üst)
        gok_grad = QLinearGradient(0, -120 + pitch_kayma, 0, pitch_kayma)
        gok_grad.setColorAt(0.0, QColor(18, 92, 148))
        gok_grad.setColorAt(1.0, QColor(56, 168, 226))
        cizici.fillRect(QRectF(-140, -160 + pitch_kayma, 280, 160), gok_grad)

        # Yeryüzü (Alt)
        yer_grad = QLinearGradient(0, pitch_kayma, 0, 120 + pitch_kayma)
        yer_grad.setColorAt(0.0, QColor(146, 84, 38))
        yer_grad.setColorAt(1.0, QColor(92, 50, 22))
        cizici.fillRect(QRectF(-140, pitch_kayma, 280, 160), yer_grad)

        # Ufuk çizgisi (0 derece su terazisi çizgisi)
        cizici.setPen(QPen(Qt.white, 2))
        cizici.drawLine(-120, int(pitch_kayma), 120, int(pitch_kayma))

        # Eğim (Pitch) kademe çizgileri (-20, -10, +10, +20 derece)
        cizici.setPen(QPen(QColor(255, 255, 255, 190), 1.3))
        cizici.setFont(QFont("Sans", 6))
        for derece in (-20, -10, 10, 20):
            y_pos = pitch_kayma - (derece * 1.8)
            genislik = 16 if abs(derece) == 10 else 24
            cizici.drawLine(int(-genislik), int(y_pos), int(genislik), int(y_pos))
            cizici.drawText(int(genislik + 3), int(y_pos + 3), f"{derece}")

        cizici.restore()

        # İç daire çerçevesi
        cizici.setPen(QPen(QColor(148, 163, 184), 2))
        cizici.setBrush(Qt.NoBrush)
        cizici.drawEllipse(QPointF(merkez_x, merkez_y), ic_yaricap, ic_yaricap)

        # 4. Sabit Merkez Drone Kanat İmleci (Sarı/Kehribar referans çizgisi)
        cizici.setPen(QPen(QColor(251, 191, 36), 3))
        cizici.drawLine(int(merkez_x - 28), int(merkez_y), int(merkez_x - 8), int(merkez_y))
        cizici.drawLine(int(merkez_x + 8), int(merkez_y), int(merkez_x + 28), int(merkez_y))
        cizici.setBrush(QBrush(QColor(251, 191, 36)))
        cizici.drawEllipse(QPointF(merkez_x, merkez_y), 3.5, 3.5)

        # Üst yön oku (Turuncu üçgen)
        ok = QPolygonF([
            QPointF(merkez_x, merkez_y - ic_yaricap + 1),
            QPointF(merkez_x - 5, merkez_y - ic_yaricap - 6),
            QPointF(merkez_x + 5, merkez_y - ic_yaricap - 6),
        ])
        cizici.setPen(Qt.NoPen)
        cizici.setBrush(QBrush(QColor(251, 191, 36)))
        cizici.drawPolygon(ok)

        # 5. Alt Sayısal Açı Göstergesi
        cizici.setPen(QColor(203, 213, 225))
        cizici.setFont(QFont("Sans", 8, QFont.Bold))
        bilgi = f"Yatış: {self.roll:+.1f}°  |  Eğim: {self.pitch:+.1f}°  |  Yön: {self.yaw:.0f}°"
        cizici.drawText(QRectF(0, 182, self.width(), 22), Qt.AlignCenter, bilgi)
