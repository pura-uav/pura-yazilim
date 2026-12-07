import cv2
import time
from ultralytics import YOLO

onceki_zaman=time.perf_counter()
model = YOLO("goruntu-isleme/yolo26n_human.pt")

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    if not ret:
        print("Kameradan görüntü alınamadı!")
        break

    sonuclar = model.predict(source=frame, conf=0.5, classes=[0], imgsz=640, verbose=False)
    cizilmis_frame = sonuclar[0].plot()
#Fps hesabı
    simdi = time.perf_counter()
    gecen_zaman= simdi - onceki_zaman
    onceki_zaman = simdi
    fps= 1 / gecen_zaman

    cv2.putText(cizilmis_frame, f"FPS: {fps:.1f}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)    
    cv2.imshow("Webcam", cizilmis_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

