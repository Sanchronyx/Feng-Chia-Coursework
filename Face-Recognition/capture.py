import cv2
import os

# 設定儲存資料夾
output_dir = "images"
os.makedirs(output_dir, exist_ok=True)

# 載入 Haar Cascade 人臉模型
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(cascade_path)

# 啟動攝影機
cap = cv2.VideoCapture(0)
cv2.namedWindow("Multi Face Capture - Press 'c' to confirm, 'q' to quit")

captured_face = None
frame_to_show = None
saved_names = set()

while True:
    ret, frame = cap.read()
    if not ret:
        print("無法讀取攝影機")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    frame_to_show = frame.copy()

    for (x, y, w, h) in faces:
        captured_face = frame[y:y + h, x:x + w]
        captured_face = cv2.resize(captured_face, (160, 160))
        cv2.rectangle(frame_to_show, (x, y), (x + w, y + h), (0, 255, 0), 2)
        break  # 僅處理第一張臉

    cv2.imshow("Multi Face Capture - Press 'c' to confirm, 'q' to quit", frame_to_show)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('c') and captured_face is not None:
        cv2.imshow("Detected Face", captured_face)
        cv2.waitKey(300)

        person_name = input("請輸入此人的名稱：").strip()
        if not person_name:
            print("[!] 名稱不能為空，請重新輸入。")
            continue

        filename = os.path.join(output_dir, f"{person_name}.jpg")

        if os.path.exists(filename):
            print(f"[!] 檔案 {filename} 已存在，請確認是否要覆蓋或改名。")
        else:
            cv2.imwrite(filename, captured_face)
            print(f"[✓] 已儲存：{filename}")
            saved_names.add(person_name)

    elif key == ord('q'):
        print("使用者中止，已儲存以下人員：", ", ".join(saved_names))
        break

cap.release()
cv2.destroyAllWindows()
