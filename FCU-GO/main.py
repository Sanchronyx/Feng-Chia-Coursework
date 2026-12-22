import cv2
import numpy as np
from registerQRCode import get_user_input, register_qr_code
from scanQRCode import scan_qr_code
from history import display_history

current_state = "main_menu"
hover_button = None
menu_selection = None

# Initialize menu image
menu_image = np.ones((600, 800, 3), dtype=np.uint8) * 255

# Draw buttons
def draw_buttons(image, hover=None):
    # Button 1 - Register QR Code
    if hover == 1:
        cv2.rectangle(image, (50, 120), (750, 180), (200, 200, 200), -1)  # Hover color
    else:
        cv2.rectangle(image, (50, 120), (750, 180), (0, 0, 0), 2)
    cv2.putText(image, "1. Register QR Code", (60, 160), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    # Button 2 - Scan QR Code
    if hover == 2:
        cv2.rectangle(image, (50, 220), (750, 280), (200, 200, 200), -1)  # Hover color
    else:
        cv2.rectangle(image, (50, 220), (750, 280), (0, 0, 0), 2)
    cv2.putText(image, "2. Scan QR Code", (60, 260), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    # Button 3 - History
    if hover == 3:
        cv2.rectangle(image, (50, 320), (750, 380), (200, 200, 200), -1)  # Hover color
    else:
        cv2.rectangle(image, (50, 320), (750, 380), (0, 0, 0), 2)
    cv2.putText(image, "3. History", (60, 360), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    # Button 4 - Terminate
    if hover == 4:
        cv2.rectangle(image, (50, 420), (750, 480), (200, 200, 200), -1)  # Hover color
    else:
        cv2.rectangle(image, (50, 420), (750, 480), (0, 0, 0), 2)
    cv2.putText(image, "4. Terminate", (60, 460), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

def onMouseAction(event, x, y, flags, param):
    global hover_button, menu_selection, current_state
    if event == cv2.EVENT_LBUTTONDOWN:
        if 50 < x < 750 and 130 < y < 180:
            if current_state == "main_menu":
                print("Register QR Code selected")
                menu_selection = "register"
        elif 50 < x < 750 and 230 < y < 280:
            if current_state == "main_menu":
                print("Scan QR Code selected")
                menu_selection = "scan"
        elif 50 < x < 750 and 330 < y < 380:
            if current_state == "main_menu":
                print("History selected")
                menu_selection = "history"
        elif 50 < x < 750 and 430 < y < 480:
            print("Terminate selected")
            cv2.destroyAllWindows()
            exit(0)
            
    elif event == cv2.EVENT_MOUSEMOVE:
        if 50 < x < 750 and 130 < y < 180:
            hover_button = 1
        elif 50 < x < 750 and 230 < y < 280:
            hover_button = 2
        elif 50 < x < 750 and 330 < y < 380:
            hover_button = 3
        elif 50 < x < 750 and 430 < y < 480:
            hover_button = 4
        else:
            hover_button = None

def main_menu():
    global hover_button, menu_selection, current_state, personal_information
    hover_button = None
    menu_selection = None
    current_state = "main_menu"

    while True:
        cv2.namedWindow('Menu')
        cv2.setMouseCallback('Menu', onMouseAction)

        while current_state == "main_menu":
            menu_image_copy = menu_image.copy()
            draw_buttons(menu_image_copy, hover_button)
            cv2.imshow('Menu', menu_image_copy)

            key = cv2.waitKey(100)
            if key == ord('q') or key == 27:  # 27 is the Escape key
                cv2.destroyAllWindows()
                return
            elif menu_selection == "register":
                personal_information = get_user_input()  # Get user input
                if personal_information is None:
                    print("User cancelled registration, returning to main menu.")
                    menu_selection = None  # Reset menu selection
                    current_state = "main_menu"  # Return to the main menu
                    break  # Break the inner loop to reinitialize the window
                else:
                    print("User input received, registering QR code.")
                    register_qr_code(personal_information)
                    menu_selection = None  # Reset menu selection
                    current_state = "main_menu"  # Go back to main menu
                    break  # Break the inner loop to reinitialize the window
            elif menu_selection == "scan":
                print("Scanning QR code.")
                scan_qr_code()
                menu_selection = None  # Reset menu selection
                current_state = "main_menu"  # Go back to main menu
                print("Returning to main menu after scan.")
                break  # Break the inner loop to reinitialize the window
            elif menu_selection == "history":
                display_history()
                menu_selection = None  # Reset menu selection
                current_state = "main_menu"  # Go back to main menuq
                break  # Break the inner loop to reinitialize the window

        if cv2.getWindowProperty('Menu', cv2.WND_PROP_VISIBLE) >= 1:
            cv2.destroyWindow('Menu')  # Ensure the 'Menu' window is closed before reinitializing

if __name__ == "__main__":
    main_menu()
