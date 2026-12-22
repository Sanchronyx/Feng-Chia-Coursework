from tkinter import messagebox, simpledialog, filedialog, Tk, colorchooser
from ttkbootstrap import Style
from ttkbootstrap.widgets import Button, Label, Entry
import qrcode
import requests
import base64
import csv
from PIL import Image
import cv2
import numpy as np
import os

IMGUR_CLIENT_ID = os.getenv("IMGUR_CLIENT_ID", "")

current_window = None
customized_img = None

def close_current_window(window):
    global current_window
    current_window = None
    window.destroy()

def create_qr_code():
    global current_window
    if current_window:
        current_window.destroy()
        current_window = None

    def qr_type_selected(choice):
        if choice == "text":
            create_text_qr_code()
        elif choice == "image":
            encode_image_to_qr()
        elif choice == "batch":
            batch_create_qr_codes()
        else:
            messagebox.showerror("Error", "Invalid option selected")

    root = Tk()
    current_window = root
    style = Style(theme='flatly')
    root.withdraw()  
    root.deiconify()  

    label = Label(root, text="Choose the type of QR code to create:", bootstyle="primary")
    label.pack(pady=10)

    Button(root, text="Create Text QR Code", command=lambda: qr_type_selected("text"), bootstyle='primary').pack(pady=5)
    Button(root, text="Create Image QR Code", command=lambda: qr_type_selected("image"), bootstyle='success').pack(pady=5)
    Button(root, text="Batch Create Text QR Codes", command=lambda: qr_type_selected("batch"), bootstyle='info').pack(pady=5)

    root.protocol("WM_DELETE_WINDOW", lambda: close_current_window(root))
    root.mainloop()

def create_text_qr_code():
    global current_window
    if current_window:
        current_window.destroy()
        current_window = None

    root = Tk()
    current_window = root
    style = Style(theme='flatly')
    root.title("Enter Text for QR Code")
    root.geometry("400x200")

    label = Label(root, text="Enter the data for the QR code:", bootstyle="primary")
    label.pack(pady=10)

    text_entry = Entry(root, width=50, bootstyle="primary")
    text_entry.pack(pady=10)

    def submit_text():
        data = text_entry.get()
        if data:
            error_correction_level = simpledialog.askstring("Input", "Enter error correction level (L, M, Q, H):").upper()
            error_correction = {
                'L': qrcode.constants.ERROR_CORRECT_L,
                'M': qrcode.constants.ERROR_CORRECT_M,
                'Q': qrcode.constants.ERROR_CORRECT_Q,
                'H': qrcode.constants.ERROR_CORRECT_H
            }.get(error_correction_level, qrcode.constants.ERROR_CORRECT_L)

            qr = qrcode.QRCode(
                version=1,
                error_correction=error_correction,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)

            img = qr.make_image(fill_color="black", back_color="white")
            img = img.convert("RGB")

            customize_qr_code(img)

        close_current_window(root)

    Button(root, text="Submit", command=submit_text, bootstyle='primary').pack(pady=10)
    root.protocol("WM_DELETE_WINDOW", lambda: close_current_window(root))
    root.mainloop()

def encode_image_to_qr():
    global current_window
    if current_window:
        current_window.destroy()
        current_window = None

    root = Tk()
    current_window = root
    style = Style(theme='flatly')
    root.withdraw()  
    root.deiconify()  

    file_path = filedialog.askopenfilename(title="Select Image", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
    if file_path:
        image_url = upload_image_to_imgur(file_path)
        if image_url:
            error_correction_level = simpledialog.askstring("Input", "Enter error correction level (L, M, Q, H):").upper()
            error_correction = {
                'L': qrcode.constants.ERROR_CORRECT_L,
                'M': qrcode.constants.ERROR_CORRECT_M,
                'Q': qrcode.constants.ERROR_CORRECT_Q,
                'H': qrcode.constants.ERROR_CORRECT_H
            }.get(error_correction_level, qrcode.constants.ERROR_CORRECT_L)

            qr = qrcode.QRCode(
                version=1,
                error_correction=error_correction,
                box_size=10,
                border=4,
            )
            qr.add_data(image_url)
            qr.make(fit=True)

            img = qr.make_image(fill_color="black", back_color="white")
            img = img.convert("RGB")

            customize_qr_code(img)

    close_current_window(root)

def upload_image_to_imgur(image_path):
    headers = {
        'Authorization': f'Client-ID {IMGUR_CLIENT_ID}'
    }
    try:
        with open(image_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
            response = requests.post(
                "https://api.imgur.com/3/image",
                headers=headers,
                data={
                    "image": image_data,
                    "type": "base64"
                }
            )
            response_data = response.json()
            if response.status_code == 200:
                return response_data["data"]["link"]
            else:
                print(f"Failed to upload image. Status code: {response.status_code}, Response: {response_data}")
                return None
    except Exception as e:
        print(f"An error occurred during image upload: {e}")
        return None

def batch_create_qr_codes():
    global current_window, customized_img
    if current_window:
        current_window.destroy()
        current_window = None

    root = Tk()
    current_window = root
    style = Style(theme='flatly')
    root.withdraw()  
    root.deiconify() 

    base_name = simpledialog.askstring("Input", "Enter the base name for the QR code files:")
    color_code = colorchooser.askcolor(title="Choose QR Code Color")[1]
    error_correction_level = simpledialog.askstring("Input", "Enter error correction level (L, M, Q, H):").upper()
    error_correction = {
        'L': qrcode.constants.ERROR_CORRECT_L,
        'M': qrcode.constants.ERROR_CORRECT_M,
        'Q': qrcode.constants.ERROR_CORRECT_Q,
        'H': qrcode.constants.ERROR_CORRECT_H
    }.get(error_correction_level, qrcode.constants.ERROR_CORRECT_L)

    file_path = filedialog.askopenfilename(title="Select CSV File", filetypes=[("CSV files", "*.csv")])
    if file_path and base_name and color_code and error_correction_level:
        with open(file_path, newline='', encoding='utf-8-sig') as csvfile:
            reader = csv.reader(csvfile)
            for idx, row in enumerate(reader):
                data = row[0]

                qr = qrcode.QRCode(
                    version=1,
                    error_correction=error_correction,
                    box_size=10,
                    border=4,
                )
                qr.add_data(data)
                qr.make(fit=True)

                img = qr.make_image(fill_color="black", back_color="white")
                img = img.convert("RGB")

                customized_img = customize(img, fill_color=color_code)
                filename = f"{base_name}_{idx + 1}.png"
                customized_img.save(filename)

        messagebox.showinfo("Success", "Batch QR codes created successfully")

    close_current_window(root)

def customize_qr_code(img):
    global current_window, customized_img
    if current_window:
        current_window.destroy()
        current_window = None

    root = Tk()
    current_window = root
    style = Style(theme='flatly')
    root.title("Customize QR Code")
    root.geometry("400x200")

    def choose_color():
        global customized_img
        color_code = colorchooser.askcolor(title="Choose QR Code Color")[1]
        if color_code:
            customized_img = customize(img, fill_color=color_code)
            customized_img.show()

    def done():
        global current_window, customized_img
        filename = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if filename:
            customized_img.save(filename)
            messagebox.showinfo("Success", f"QR code saved as {filename}")
        close_current_window(root)

    Label(root, text="Would you like to customize your QR code?", bootstyle="primary").pack(pady=10)
    Button(root, text="Change Color", command=choose_color, bootstyle='primary').pack(pady=5)
    Button(root, text="Done", command=done, bootstyle='danger').pack(pady=5)

    root.protocol("WM_DELETE_WINDOW", lambda: close_current_window(root))
    root.mainloop()

def customize(img, fill_color="black"):

    img_array = np.array(img.convert("RGB"))

    fill_color = fill_color.lstrip('#')
    fill_color_rgb = tuple(int(fill_color[i:i+2], 16) for i in (0, 2, 4))
    print(f"Selected color (RGB): {fill_color_rgb}")

    mask = cv2.inRange(img_array, (0, 0, 0), (10, 10, 10))
    print(f"Mask shape: {mask.shape}, unique values: {np.unique(mask)}")

    img_array[mask == 255] = fill_color_rgb
    
    img = Image.fromarray(img_array)
    return img

if __name__ == "__main__":
    create_qr_code()
