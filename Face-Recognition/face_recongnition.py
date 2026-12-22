import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
import tensorflow as tf

import cv2
import numpy as np
from keras_facenet import FaceNet

# 初始化 FaceNet 嵌入器
embedder = FaceNet()
known_embeddings = []
known_names = []

# 建立人臉資料庫（讀取 images 資料夾）
known_faces_dir = "images"
for filename in os.listdir(known_faces_dir):
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        path = os.path.join(known_faces_dir, filename)
        img = cv2.imread(path)
        if img is None:
            continue
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        embedding = embedder.embeddings([rgb])[0]
        name = os.path.splitext(filename)[0]
        known_embeddings.append(embedding)
        known_names.append(name)

# 啟用 webcam
cap = cv2.VideoCapture(0)
cv2.namedWindow("Real-time Face Recognition - Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = embedder.extract(rgb_frame, threshold=0.95)

    for result in results:
        x, y, w, h = result['box']
        face = rgb_frame[y:y+h, x:x+w]
        try:
            embedding = embedder.embeddings([face])[0]
        except:
            continue

        # 計算與每張已知臉的距離
        distances = [np.linalg.norm(embedding - known_embedding) for known_embedding in known_embeddings]
        min_dist = min(distances)
        min_index = distances.index(min_dist)

        if min_dist < 0.7:
            name = known_names[min_index]
            label = f'{name} ({min_dist:.2f})'
        else:
            label = "Unknown"

        # 顯示辨識框與名字
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, label, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Real-time Face Recognition - Press 'q' to quit", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
