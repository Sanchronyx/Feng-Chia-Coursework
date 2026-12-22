import cv2
import numpy as np
from openpyxl import load_workbook

def draw_text(image, text, position, font_scale=0.5, thickness=1): # Draws text on the image
    # Split text into multiple lines if it exceeds a certain length
    max_width = 750  # Maximum width for text before going to a new line
    words = text.split() # Split the text inputted into a new list of words
    lines = [] # Initially has an empty list of lines
    current_line = words[0]
    
    for word in words[1:]: # Iterates through all the words
        if cv2.getTextSize(current_line + ' ' + word, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0][0] < max_width:
            current_line += ' ' + word # If it doesn't exceed the width, add to current line
        else:
            lines.append(current_line) # Creates a new line and adds words
            current_line = word
    lines.append(current_line)
    
    for i, line in enumerate(lines): # Draw the lines on the image
        y_offset = position[1] + i * (cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0][1] + 10)
        cv2.putText(image, line, (position[0], y_offset), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness) # FORMAT

def display_history(): 
    excel_file = 'data.xlsx'
    try:
        workbook = load_workbook(excel_file)
    except Exception as e:
        print(f"Failed to load workbook: {e}")
        return

    cv2.namedWindow('History')
    history_image = np.ones((600, 800, 3), dtype=np.uint8) * 255

    y_offset = 50
    print("Reading Excel data...")

    for sheet_name in workbook.sheetnames:
        print(f"Processing sheet: {sheet_name}")  # Debug print for sheet name
        sheet = workbook[sheet_name]
        if sheet.max_row < 2 or sheet.max_column < 6:  # Skip empty or invalid sheets
            print(f"Skipping sheet {sheet_name} due to insufficient rows/columns")
            continue

        for row in sheet.iter_rows(min_row=2, values_only=True):
            print(f"Row: {row}")  # Debug print to see what is being read from the Excel file
            student_id = row[2] if row[2] else "Unknown"
            date_created = row[4] if row[4] else "Unknown"
            last_accessed = row[5] if row[5] else "Never"

            print(f"Student ID: {student_id}, Date Created: {date_created}, Last Accessed: {last_accessed}")  # Additional debug print

            text = f"{student_id}: Date Created: {date_created} || Last Used: {last_accessed}"
            draw_text(history_image, text, (10, y_offset), font_scale=0.5, thickness=1)
            y_offset += 30

            if y_offset + 30 > history_image.shape[0]:  # Check if y_offset goes beyond the image height
                break

    draw_text(history_image, "Back", (20, history_image.shape[0] - 26), font_scale=0.5, thickness=1)
    cv2.rectangle(history_image, (5, history_image.shape[0] - 45), (75, history_image.shape[0] - 15), (0, 0, 0), 1)  # Draw the back button

    back_clicked = False

    def onMouseAction(event, x, y, flags, param):
        nonlocal back_clicked
        if event == cv2.EVENT_LBUTTONDOWN:
            if 5 < x < 75 and history_image.shape[0] - 45 < y < history_image.shape[0] - 15:
                back_clicked = True
                print("Back button clicked")  # Debug print for back button click

    cv2.setMouseCallback('History', onMouseAction)

    while not back_clicked:
        cv2.imshow('History', history_image)
        key = cv2.waitKey(100)
        if key == 27:  # Esc key
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    display_history()
