import cv2

rtsp_url = "rtsp://admin:123456@192.168.1.100:554/h264/ch1/main/av_stream"  # change this

cap = cv2.VideoCapture(rtsp_url)

if not cap.isOpened():
    print("Failed to open RTSP stream")
else:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to get frame")
            break
        cv2.imshow("Camera", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
