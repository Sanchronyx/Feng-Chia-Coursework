import cv2
import numpy as np
from pyzbar.pyzbar import decode
import threading
import queue
from tkinter import Tk, filedialog, messagebox

camera_id = 0
width = 640
height = 480

data_queue = queue.Queue()

def scan_qr_code():
    try:
        camera = cv2.VideoCapture(camera_id)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        while True:
            success, image = camera.read()
            if not success:
                print("Failed to capture image")
                break

            for barcode in decode(image):
                barcode_data = barcode.data.decode('utf-8')
                print(barcode_data)
                barcode_box = np.array([barcode.polygon], np.int32)
                barcode_box = barcode_box.reshape((-1, 1, 2))
                cv2.polylines(image, [barcode_box], True, (0, 255, 255))
                barcode_rect = barcode.rect
                cv2.putText(image, barcode_data, (barcode_rect[0], barcode_rect[1]), cv2.FONT_HERSHEY_COMPLEX_SMALL, 0.9, (0, 255, 255), 2)

                camera.release()
                cv2.destroyAllWindows()
                data_queue.put(barcode_data)
                return

            cv2.imshow("Scanned Barcode QR Code", image)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        camera.release()
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"An error occurred: {e}")

def start_scan_qr_code():
    print("Starting QR code scanning")
    thread = threading.Thread(target=scan_qr_code)
    thread.start()

def batch_decode_qr_codes():
    file_paths = filedialog.askopenfilenames(title="Select Images", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
    results = []
    for file_path in file_paths:
        img = cv2.imread(file_path)
        decoded_objects = decode(img)
        for obj in decoded_objects:
            results.append(obj.data.decode('utf-8'))

    with open("decoded_results.txt", "w") as file:
        for result in results:
            file.write(result + "\n")

    messagebox.showinfo("Success", "Decoded results saved to decoded_results.txt")
