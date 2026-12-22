import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import webbrowser
import os
import sys

# Fix DPI awareness for Windows to prevent blurry text
if sys.platform == "win32":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

class AO3FandomsAppSimple:
    def __init__(self, root):
        self.root = root
        self.root.title("AO3 Fandoms Explorer")
        self.root.geometry("1400x900")
        self.root.configure(bg='white')

        # Data
        self.fandoms = []
        self.filtered_fandoms = []
        self.current_sort = 'work_count'
        self.sort_reverse = True
        self.current_page = 1
        self.items_per_page = 25

        # Colors
        self.colors = {
            'primary': '#3b82f6',
            'secondary': '#f8fafc',
            'text': '#1f2937',
            'border': '#e5e7eb'
        }

        # Create interface
        self.create_interface()
        self.load_data()

    def create_interface(self):
        """Create the main interface."""
        # Header
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                              text="AO3 Fandoms Explorer",
                              font=('Arial', 20, 'bold'),
                              bg=self.colors['primary'],
                              fg='white')
        title_label.pack(pady=20)

        # Main content
        content_frame = tk.Frame(self.root, bg='white')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Search section
        search_frame = tk.Frame(content_frame, bg='white')
        search_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(search_frame, text="Search:", font=('Arial', 12), bg='white').pack(side=tk.LEFT)

        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=('Arial', 11), width=30)
        search_entry.pack(side=tk.LEFT, padx=(10, 20))

        # Filter section
        tk.Label(search_frame, text="Min Works:", font=('Arial', 12), bg='white').pack(side=tk.LEFT)

        self.min_works_var = tk.StringVar(value="0")
        min_works_entry = tk.Entry(search_frame, textvariable=self.min_works_var, font=('Arial', 11), width=10)
        min_works_entry.pack(side=tk.LEFT, padx=(10, 20))
        min_works_entry.bind('<KeyRelease>', self.on_search)

        # Clear button
        clear_btn = tk.Button(search_frame, text="Clear", command=self.clear_filters, bg=self.colors['primary'], fg='white')
        clear_btn.pack(side=tk.LEFT, padx=10)

        # Statistics
        stats_frame = tk.Frame(content_frame, bg=self.colors['secondary'])
        stats_frame.pack(fill=tk.X, pady=(0, 20))

        self.stats_label = tk.Label(stats_frame, text="Statistics will appear here",
                                   font=('Arial', 11), bg=self.colors['secondary'], pady=10)
        self.stats_label.pack()

        # Table
        table_frame = tk.Frame(content_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview
        columns = ('rank', 'name', 'works', 'tier')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)

        # Headings
        self.tree.heading('rank', text='Rank')
        self.tree.heading('name', text='Fandom Name')
        self.tree.heading('works', text='Works')
        self.tree.heading('tier', text='Popularity')

        # Column widths
        self.tree.column('rank', width=80, anchor='center')
        self.tree.column('name', width=400, anchor='w')
        self.tree.column('works', width=100, anchor='e')
        self.tree.column('tier', width=150, anchor='center')

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Pagination
        pagination_frame = tk.Frame(content_frame, bg='white')
        pagination_frame.pack(fill=tk.X, pady=(10, 0))

        self.prev_btn = tk.Button(pagination_frame, text="← Previous", command=self.prev_page)
        self.prev_btn.pack(side=tk.LEFT)

        self.page_info = tk.Label(pagination_frame, text="Page 1", font=('Arial', 10), bg='white')
        self.page_info.pack(side=tk.LEFT, padx=20)

        self.next_btn = tk.Button(pagination_frame, text="Next →", command=self.next_page)
        self.next_btn.pack(side=tk.LEFT)

        # Export button
        export_btn = tk.Button(pagination_frame, text="Export Data", command=self.export_data,
                              bg=self.colors['primary'], fg='white')
        export_btn.pack(side=tk.RIGHT)

        # Interactions
        self.tree.bind('<Double-1>', self.open_ao3_page)

    def load_data(self):
        """Load data from JSON file."""
        try:
            file_path = os.path.join(os.path.dirname(__file__), 'ao3_anime_manga_fandoms.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                self.fandoms = json.load(f)

            self.apply_filters()
            messagebox.showinfo("Success", f"Loaded {len(self.fandoms):,} fandoms successfully!")

        except FileNotFoundError:
            messagebox.showerror("Error", "ao3_anime_manga_fandoms.json not found!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")

    def on_search(self, *args):
        """Handle search and filter changes."""
        self.current_page = 1
        self.apply_filters()

    def apply_filters(self):
        """Apply search and filters."""
        search_term = self.search_var.get().lower()
        try:
            min_works = int(self.min_works_var.get()) if self.min_works_var.get() else 0
        except ValueError:
            min_works = 0

        self.filtered_fandoms = []
        for fandom in self.fandoms:
            if search_term and search_term not in fandom['name'].lower():
                continue
            if fandom['work_count'] < min_works:
                continue
            self.filtered_fandoms.append(fandom)

        # Sort by work count descending
        self.filtered_fandoms.sort(key=lambda x: x['work_count'], reverse=True)

        self.update_display()

    def update_display(self):
        """Update the table display."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Calculate pagination
        start_idx = (self.current_page - 1) * self.items_per_page
        end_idx = start_idx + self.items_per_page
        page_data = self.filtered_fandoms[start_idx:end_idx]

        # Add data to table
        for i, fandom in enumerate(page_data, start_idx + 1):
            rank = i
            name = fandom['name']
            works = f"{fandom['work_count']:,}"
            tier = fandom.get('popularity_tier', 'Unknown')

            self.tree.insert('', 'end', values=(rank, name, works, tier))

        # Update statistics
        if self.fandoms:
            total_works = sum(f['work_count'] for f in self.fandoms)
            filtered_count = len(self.filtered_fandoms)
            self.stats_label.config(text=f"Total: {len(self.fandoms):,} fandoms • "
                                         f"Filtered: {filtered_count:,} fandoms • "
                                         f"Total Works: {total_works:,}")

        # Update pagination
        total_items = len(self.filtered_fandoms)
        max_pages = (total_items - 1) // self.items_per_page + 1 if total_items > 0 else 1

        self.page_info.config(text=f"Page {self.current_page} of {max_pages}")
        self.prev_btn.config(state='normal' if self.current_page > 1 else 'disabled')
        self.next_btn.config(state='normal' if self.current_page < max_pages else 'disabled')

    def prev_page(self):
        """Go to previous page."""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_display()

    def next_page(self):
        """Go to next page."""
        max_pages = (len(self.filtered_fandoms) - 1) // self.items_per_page + 1
        if self.current_page < max_pages:
            self.current_page += 1
            self.update_display()

    def clear_filters(self):
        """Clear all filters."""
        self.search_var.set("")
        self.min_works_var.set("0")
        self.current_page = 1
        self.apply_filters()

    def open_ao3_page(self, event=None):
        """Open selected fandom in AO3."""
        selection = self.tree.selection()
        if not selection:
            return

        item = self.tree.item(selection[0])
        fandom_name = item['values'][1]

        fandom_data = next((f for f in self.filtered_fandoms if f['name'] == fandom_name), None)
        if fandom_data and 'url' in fandom_data:
            webbrowser.open(fandom_data['url'])
        else:
            messagebox.showwarning("Warning", "No URL available for this fandom")

    def export_data(self):
        """Export filtered data to CSV."""
        if not self.filtered_fandoms:
            messagebox.showwarning("Warning", "No data to export")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Filtered Data"
        )

        if file_path:
            try:
                import csv
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['rank', 'name', 'work_count', 'popularity_tier', 'url']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                    writer.writeheader()
                    for i, fandom in enumerate(self.filtered_fandoms, 1):
                        writer.writerow({
                            'rank': i,
                            'name': fandom['name'],
                            'work_count': fandom['work_count'],
                            'popularity_tier': fandom.get('popularity_tier', 'Unknown'),
                            'url': fandom.get('url', '')
                        })

                messagebox.showinfo("Success", f"Exported {len(self.filtered_fandoms):,} records successfully!")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to export data: {str(e)}")

def main():
    root = tk.Tk()
    app = AO3FandomsAppSimple(root)
    root.mainloop()

if __name__ == "__main__":
    main()