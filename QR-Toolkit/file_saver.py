from docx import Document
from fpdf import FPDF
import tkinter as tk
from tkinter import filedialog, messagebox

def save_as_text(data, filename):
    try:
        with open(filename, "w") as file:
            file.write(data)
        messagebox.showinfo("Success", f"File saved as {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save file: {e}")

def save_as_word(data, filename):
    try:
        doc = Document()
        doc.add_paragraph(data)
        doc.save(filename)
        messagebox.showinfo("Success", f"File saved as {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save file: {e}")

def save_as_pdf(data, filename):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, data)
        pdf.output(filename)
        messagebox.showinfo("Success", f"File saved as {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save file: {e}")

def ask_save_format_and_save(data):
    def save_format_selected(choice):
        if choice == ".txt":
            filetypes = [("Text File", "*.txt")]
            save_function = save_as_text
        elif choice == ".docx":
            filetypes = [("Word Document", "*.docx")]
            save_function = save_as_word
        elif choice == ".pdf":
            filetypes = [("PDF Document", "*.pdf")]
            save_function = save_as_pdf
        else:
            messagebox.showerror("Error", "Unsupported file format")
            return

        filename = filedialog.asksaveasfilename(defaultextension=choice, filetypes=filetypes)
        if filename:
            save_function(data, filename)

    root = tk.Tk()
    root.withdraw()  
    root.deiconify() 

    label = tk.Label(root, text="Choose a format to save the data:")
    label.pack(pady=10)

    tk.Button(root, text="Save as .txt", command=lambda: save_format_selected(".txt")).pack(pady=5)
    tk.Button(root, text="Save as .docx", command=lambda: save_format_selected(".docx")).pack(pady=5)
    tk.Button(root, text="Save as .pdf", command=lambda: save_format_selected(".pdf")).pack(pady=5)

    root.mainloop()
