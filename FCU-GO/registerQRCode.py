import cv2
import json
import qrcode
import os
import numpy as np
from openpyxl import Workbook, load_workbook
from datetime import datetime

def draw_text(image, text, position, font_scale=1, thickness=2): # Function for input
    cv2.putText(image, text, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness) # Writes text to the image

def get_user_input(): # Accepts the user input
    inputs = ["English Name", "Date of Birth", "Student ID", "Password"] # List of the input
    user_input = {key: "" for key in inputs} # Initially all inputs are given empty values
    current_input = "" # Initialized to have nothing
    input_index = 0 # Current index that keeps track of words being input
    back_clicked = False # Checks whether back is clicked

    def onMouseAction(event, x, y, flags, param): # Define actions of button clicks
        nonlocal back_clicked
        if event == cv2.EVENT_LBUTTONDOWN: 
            if 40 < x < 150 and 530 < y < 580:
                back_clicked = True # Define the back click

    cv2.namedWindow("Register QR Code")
    cv2.setMouseCallback("Register QR Code", onMouseAction) # Mouse Works on the Register QR Code window

    while input_index < len(inputs): # Loop the image until all values have been input
        input_image = np.ones((600, 800, 3), dtype=np.uint8) * 255 

        for i, key in enumerate(inputs): # i is index & key is current element. Ensures all fields receive input
            draw_text(input_image, f"{key}: {user_input[key]}", (50, 100 + i * 50)) # Format
            if i == input_index: # Checks to see whether t he user is currently inputting information here
                draw_text(input_image, current_input + '_', (300, 100 + i * 50))  # Draw the line for input

        draw_text(input_image, "Back", (65, 560), font_scale=0.8, thickness=1) # Write text for the back button
        cv2.rectangle(input_image, (40, 530), (150, 580), (0, 0, 0), 2)  # Draw rectangle for the back button

        cv2.imshow("Register QR Code", input_image) # Image is redrawn every 100 milliseconds to provide input updates
        key = cv2.waitKey(100)

        if key == 13:  # Enter key
            user_input[inputs[input_index]] = current_input # Adds the current input to the present field
            current_input = "" # Resets current input to an empty string
            input_index += 1 # Movess to the next field (line) 
        elif key == 8:  # Backspace key
            current_input = current_input[:-1] # Removes the last character
        elif key == 27 or back_clicked:  # Esc key or Back button
            cv2.destroyAllWindows()
            return None  # Return None if the user wants to go back
        elif key != -1 and key < 256:  # Any other key (ASCII only)
            current_input += chr(key) # Adds alphanumeric values to the input

    cv2.destroyAllWindows()
    return user_input # Update all input values

def register_qr_code(personal_information): # Facial features that will be stored in the QR Code
    face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml") # Face detection model
    capture = cv2.VideoCapture(0) # Continuously refresh the camera

    def detect_bounding_box(video): # Square that appears on the face
        gray_image = cv2.cvtColor(video, cv2.COLOR_BGR2GRAY) # Converts the video to grayscale
        gray_image = cv2.equalizeHist(gray_image)  # Apply histogram equalization
        faces = face_classifier.detectMultiScale(gray_image, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40), flags=cv2.CASCADE_SCALE_IMAGE) # Return face values
        for (x, y, w, h) in faces: # Iterate through all the values in the face
            cv2.rectangle(video, (x, y), (x + w, y + h), (0, 255, 0), 2) # Draws a rectangle around detected face values
        return faces, gray_image # Returns the face and gray scale image

    faces_data = [] # Initializes an empty list to store the facial features data
    labels = [] # Stores identifiers corresponding to the face region
    face_id = personal_information["Student ID"] # Attatched to the Student ID

    while True: # Infinite loop for the camera
        ret, frame = capture.read() # ret checks to see whether anything is captured, frame is the video feed
        if not ret:
            break # If frame isn't captured successfully then it's exited.
        faces, gray_image = detect_bounding_box(frame) # Bounding box shows up when facial tuples are found
        cv2.imshow("Register Face", frame)
        key = cv2.waitKey(1) # Refreshes constantly
        if key == ord('q'): # Saves the captured face if there's a bounding box and q is also pressed
            if len(faces) > 0: # Checks whether there are faces in the frame
                (x, y, w, h) = faces[0]  # Assuming the first detected face
                face_region = gray_image[y:y+h, x:x+w] # Extracts information from within the bounding box
                faces_data.append(face_region) # Adds extracted information to the face_data array
                labels.append(int(face_id) if face_id.isdigit() else 1)  # Use 1 for non-integer IDs

                if len(faces_data) >= 10:  # Collect at least 10 samples
                    break
            else:
                print("No faces detected. Please try again.")
                cv2.putText(frame, "No faces detected. Please try again.", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.imshow("Register Face", frame)
                cv2.waitKey(1000)  # Display the message for a short duration

    cv2.destroyAllWindows()
    capture.release()

    if not faces_data:
        print("No features detected. Registration failed.")
        return

    # Train LBPH recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create() # Uses the values obtained from the video capture to create a data set
    recognizer.train(faces_data, np.array(labels))
    recognizer.save(f"{face_id}.yml")

    # Step 4: Store Data in QR Code
    data_string = json.dumps(personal_information) # Converts the personal information to textual information
    qr = qrcode.QRCode( # Create a QR code
        version=1, 
        error_correction=qrcode.constants.ERROR_CORRECT_L, # 7% damage
        box_size=10, # 10 x 10 pixels
        border=4, # Width of the border around the QR code
    )
    qr.add_data(data_string) # Adds the previously inputted information to the QR code
    qr.make(fit=True) # Adjusts the QR code according to the data being stored
    img = qr.make_image(fill='black', back_color='white') # Sets the colour for the QR code
    qr_code_name = f"{face_id}.png" # Creates a QR code according to the student ID
    img.save(qr_code_name) # Save the QR code
    print(f"QR Code generated and saved as '{qr_code_name}'")

    # Step 5: Save information to Excel
    excel_file = "data.xlsx"
    if os.path.exists(excel_file):
        workbook = load_workbook(excel_file)
        sheet_names = workbook.sheetnames
        if personal_information["Student ID"] in sheet_names:
            print("Error: A student with this Student ID already exists.")
            return
    else:
        workbook = Workbook()

    sheet = workbook.create_sheet(title=personal_information["Student ID"])
    sheet["A1"] = "English Name"
    sheet["B1"] = "Date of Birth"
    sheet["C1"] = "Student ID"
    sheet["D1"] = "Password"
    sheet["E1"] = "Date Created"
    sheet["F1"] = "Last Accessed"

    sheet["A2"] = personal_information["English Name"]
    sheet["B2"] = personal_information["Date of Birth"]
    sheet["C2"] = personal_information["Student ID"]
    sheet["D2"] = personal_information["Password"]
    sheet["E2"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sheet["F2"] = "Never"

    workbook.save(excel_file)
    print(f"Information saved in {excel_file}")

