import cv2
import json
import numpy as np
from openpyxl import load_workbook
from datetime import datetime

def draw_text(image, text, position, font_scale=1, thickness=2): # Accepting user input
    cv2.putText(image, text, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness) # Adds input text to the image

def extract_face_features(image, face_classifier): # Extract features using haarcascade
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) # Converts image to gray image
    gray_image = cv2.equalizeHist(gray_image)  # Apply histogram equalization
    faces = face_classifier.detectMultiScale(gray_image, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40), flags=cv2.CASCADE_SCALE_IMAGE)
    return faces, gray_image  # Return faces and the gray_image

def print_excel_info(student_id): # Print information stored in excel document
    excel_file = "data.xlsx"
    workbook = load_workbook(excel_file)
    if student_id in workbook.sheetnames:
        sheet = workbook[student_id]
        info = {
            "English Name": sheet["A2"].value,
            "Date of Birth": sheet["B2"].value,
            "Student ID": sheet["C2"].value,
            "Password": sheet["D2"].value,
            "Date Created": sheet["E2"].value,
            "Last Accessed": sheet["F2"].value
        }
        return info
    else:
        return None

def display_info(info):
    global back_clicked
    back_clicked = False # Back button

    def onMouseAction(event, x, y, flags, param):
        global back_clicked
        if event == cv2.EVENT_LBUTTONDOWN:
            if 40 < x < 150 and 530 < y < 580:
                back_clicked = True 

    cv2.namedWindow("Information")
    cv2.setMouseCallback("Information", onMouseAction) # Shows information after scan is successful

    while True:
        info_image = np.ones((600, 800, 3), dtype=np.uint8) * 255 # Draw image
        y_offset = 100

        for key, value in info.items():
            draw_text(info_image, f"{key}: {value}", (50, y_offset))
            y_offset += 50 # Formatting for each text display

        draw_text(info_image, "Back", (65, 560), font_scale=0.8, thickness=1)
        cv2.rectangle(info_image, (40, 530), (150, 580), (0, 0, 0), 2)  # Draw the back button

        cv2.imshow("Information", info_image)
        key = cv2.waitKey(100)

        if key == 27 or back_clicked:  # Esc key or Back button
            cv2.destroyAllWindows()
            break

def scan_qr_code():
    face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    capture = cv2.VideoCapture(0)
    qr_data = None # Store information
    personal_information = None # Store information

    while True:
        ret, frame = capture.read()
        if not ret:
            break

        detector = cv2.QRCodeDetector() # Initializes the QR code detector
        data, bbox, _ = detector.detectAndDecode(frame) # Contains the data, and bounding box coordinates from the QR code

        if bbox is not None: # Checks if the bounding box is detected
            for i in range(len(bbox)):
                pt1 = tuple(map(int, bbox[i][0]))
                pt2 = tuple(map(int, bbox[(i+1) % len(bbox)][0]))
                cv2.line(frame, pt1, pt2, color=(255, 0, 0), thickness=2) # Draws lines around the QR code
            if data: # if the data is detected then it stores information that was in the qr code into the following variables
                qr_data = data
                personal_information = json.loads(data)
                break

        cv2.imshow("Scan QR Code", frame)
        key = cv2.waitKey(1)
        if key == ord('q') or key == 27: # Break if 'q' or 'Esc' is pressed
            cv2.destroyAllWindows()
            return

    if personal_information: # Checks to see whether the person's profile is correct
        face_id = personal_information["Student ID"] # Extracts the student ID from personal info and saves it in face_id
        recognizer = cv2.face.LBPHFaceRecognizer_create() # Starts the facial recognition program
        try:
            recognizer.read(f"{face_id}.yml") # Read the values stored in the appropriate .yml file
        except cv2.error as e:
            print(f"Error loading model for face ID {face_id}: {e}")
            return 
        
        while True:
            ret, frame = capture.read()
            if not ret:
                break

            faces, gray_image = extract_face_features(frame, face_classifier) # Detect the faces being scanned
            for (x, y, w, h) in faces:
                face = gray_image[y:y+h, x:x+w] # Extract the regions of interest
                label, confidence = recognizer.predict(face) # Check how well the faces match
                print(f"Detected label: {label}, Confidence: {confidence}")  # Debug 
                if (label == int(face_id) if face_id.isdigit() else 1) and confidence < 54: # Less than 50 indicates it's that person
                    # Log the access time
                    workbook = load_workbook('data.xlsx')
                    sheet = workbook[face_id]
                    sheet["F2"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    workbook.save('data.xlsx')

                    # Display the info
                    info = print_excel_info(face_id)
                    if info:
                        display_info(info)
                    return  # Exit the function after finding the correct face
                else:
                    print(f"Confidence: {confidence}")
                    cv2.putText(frame, "Permission Denied", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    cv2.imshow("Verification", frame)
                    key = cv2.waitKey(1)
                    if key == ord('q') or key == 27: # Break if 'q' or 'Esc' is pressed
                        cv2.destroyAllWindows()
                        return

    cv2.destroyAllWindows()
    capture.release()
