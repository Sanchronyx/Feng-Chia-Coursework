import tkinter as tk
from tkinter import messagebox
from ttkbootstrap import Style
from ttkbootstrap.widgets import Button
from qr_scanner import start_scan_qr_code, data_queue, batch_decode_qr_codes
from qr_creator import create_qr_code
from file_saver import ask_save_format_and_save
import queue

def save_scanned_data(data):
    ask_save_format_and_save(data)

def process_queue():
    try:
        while True:
            data = data_queue.get_nowait()
            if data:
                save_scanned_data(data)
    except queue.Empty:
        pass
    root.after(100, process_queue)

def option_2():
    messagebox.showinfo("Option 2", "Option 2 selected")

def option_3():
    messagebox.showinfo("Option 3", "Option 3 selected")

def option_4():
    messagebox.showinfo("Option 4", "Option 4 selected")

def create_menu():
    global root
    root = tk.Tk()
    style = Style(theme='flatly')
    root.title("Menu")
    root.geometry("400x600")

    Button(root, text="Scan QR Code", command=start_scan_qr_code, bootstyle='primary', width=20).pack(pady=20)
    Button(root, text="Batch Decode QR Codes", command=batch_decode_qr_codes, bootstyle='primary', width=20).pack(pady=20)
    Button(root, text="Create QR Code", command=create_qr_code, bootstyle='success', width=20).pack(pady=20)
    Button(root, text="Option 4", command=option_4, bootstyle='info', width=20).pack(pady=20)

    root.after(100, process_queue)
    root.mainloop()

if __name__ == "__main__":
    create_menu()
