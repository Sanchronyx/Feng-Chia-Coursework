import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font
import json
import webbrowser
from typing import List, Dict
import os
import sys

# Fix DPI awareness for Windows to prevent blurry text
if sys.platform == "win32":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

class AO3FandomsAppRedesigned:
    def __init__(self, root):
        self.root = root
        self.root.title("AO3 Fandoms Explorer - Intuitive Design")

        # Set better scaling for crisp display
        self.root.tk.call('tk', 'scaling', 1.0)

        # Configure for high DPI displays
        self.setup_dpi_awareness()

        self.root.geometry("1600x1000")
        self.root.state('zoomed')  # Start maximized for better experience

        # Modern color scheme - improved contrast and readability
        self.colors = {
            'bg_primary': '#ffffff',        # Clean white background
            'bg_secondary': '#f8fafc',      # Light gray for panels
            'bg_accent': '#e2e8f0',         # Subtle accent areas
            'primary': '#3b82f6',           # Clear blue for primary actions
            'primary_hover': '#2563eb',     # Darker blue for hover
            'success': '#10b981',           # Green for positive actions
            'warning': '#f59e0b',           # Orange for warnings
            'danger': '#ef4444',            # Red for dangerous actions
            'text_primary': '#1f2937',      # Dark gray for main text
            'text_secondary': '#6b7280',    # Medium gray for secondary text
            'text_muted': '#9ca3af',        # Light gray for muted text
            'border': '#e5e7eb',            # Light border
            'shadow': '#00000010'           # Subtle shadow
        }

        self.root.configure(bg=self.colors['bg_primary'])

        # Data
        self.fandoms = []
        self.filtered_fandoms = []
        self.current_sort = 'work_count'
        self.sort_reverse = True
        self.current_page = 1
        self.items_per_page = 25

        # UI State
        self.sidebar_collapsed = False
        self.search_focused = False

        # Create font objects for consistent styling
        self.create_fonts()

        # Setup GUI
        self.setup_improved_styles()
        self.create_intuitive_layout()
        self.load_data()

    def create_fonts(self):
        """Create consistent font objects."""
        # Use simple tuples to avoid font parsing issues
        self.fonts = {
            'title': ('Arial', 22, 'bold'),
            'header': ('Arial', 12, 'bold'),
            'subheader': ('Arial', 11, 'bold'),
            'body': ('Arial', 10),
            'body_bold': ('Arial', 10, 'bold'),
            'small': ('Arial', 9),
            'stat_value': ('Arial', 20, 'bold'),
            'stat_label': ('Arial', 11),
            'section_title': ('Arial', 12, 'bold'),
            'section_desc': ('Arial', 10)
        }

    def setup_dpi_awareness(self):
        """Configure DPI awareness for crisp display on high-DPI screens."""
        try:
            # Get screen DPI
            self.root.update_idletasks()
            dpi = self.root.winfo_fpixels('1i')

            # Calculate scaling factor
            if dpi > 96:
                scale_factor = dpi / 96
                self.root.tk.call('tk', 'scaling', scale_factor)

            # Ensure fonts render crisply
            self.root.option_add('*Font', 'Segoe UI 10')

        except Exception as e:
            print(f"DPI setup warning: {e}")
            pass

    def setup_improved_styles(self):
        """Setup clean, professional styles following UX best practices."""
        style = ttk.Style()

        # Use a clean, modern theme as base
        style.theme_use('clam')

        # Primary button style - clear call to action
        style.configure('Primary.TButton',
                       background=self.colors['primary'],
                       foreground='white',
                       relief='flat',
                       borderwidth=0,
                       padding=(20, 12),
                       font=self.fonts['body_bold'])
        style.map('Primary.TButton',
                 background=[('hover', self.colors['primary_hover']),
                           ('active', self.colors['primary_hover'])])

        # Secondary button style
        style.configure('Secondary.TButton',
                       background=self.colors['bg_accent'],
                       foreground=self.colors['text_primary'],
                       relief='flat',
                       borderwidth=1,
                       padding=(15, 8),
                       font=self.fonts['body'])

        # Search entry with clear focus states
        style.configure('Search.TEntry',
                       fieldbackground='white',
                       borderwidth=2,
                       relief='solid',
                       bordercolor=self.colors['border'],
                       padding=(12, 8),
                       font=self.fonts['body'])
        style.map('Search.TEntry',
                 bordercolor=[('focus', self.colors['primary'])])

        # Clean table styling with improved fonts
        style.configure('Clean.Treeview',
                       background='white',
                       foreground=self.colors['text_primary'],
                       fieldbackground='white',
                       borderwidth=1,
                       relief='solid',
                       font=self.fonts['body'],
                       rowheight=40)  # Increased for better readability

        style.configure('Clean.Treeview.Heading',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       font=self.fonts['subheader'],
                       borderwidth=1,
                       relief='flat',
                       padding=(12, 10))

        # Frame styles
        style.configure('Card.TFrame',
                       background='white',
                       relief='flat',
                       borderwidth=1,
                       lightcolor=self.colors['border'],
                       darkcolor=self.colors['border'])

        style.configure('Sidebar.TFrame',
                       background=self.colors['bg_secondary'],
                       relief='flat')

    def create_intuitive_layout(self):
        """Create an intuitive, user-friendly layout following UX best practices."""
        # Main container with proper margins
        self.main_container = tk.Frame(self.root, bg=self.colors['bg_primary'])
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Create main layout sections
        self.create_header_section()
        self.create_main_content_area()
        self.create_status_footer()

    def create_header_section(self):
        """Create a clear, informative header section."""
        header_frame = tk.Frame(self.main_container, bg=self.colors['primary'], height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)

        # Header content with proper spacing
        header_content = tk.Frame(header_frame, bg=self.colors['primary'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # Title and description
        title_label = tk.Label(header_content,
                              text="AO3 Fandoms Explorer",
                              font=self.fonts['title'],
                              bg=self.colors['primary'],
                              fg='white')
        title_label.pack(side=tk.LEFT, anchor='w')

        # Quick stats in header for immediate context
        self.header_stats = tk.Label(header_content,
                                    text="Loading fandoms...",
                                    font=self.fonts['stat_label'],
                                    bg=self.colors['primary'],
                                    fg='white')
        self.header_stats.pack(side=tk.RIGHT, anchor='e')

    def create_main_content_area(self):
        """Create the main content area with sidebar and data view."""
        content_frame = tk.Frame(self.main_container, bg=self.colors['bg_primary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Sidebar for controls (left side)
        self.create_sidebar(content_frame)

        # Main data area (right side)
        self.create_data_area(content_frame)

    def create_sidebar(self, parent):
        """Create an intuitive sidebar with clear sections."""
        # Sidebar container
        sidebar_container = tk.Frame(parent, bg=self.colors['bg_secondary'], width=350)
        sidebar_container.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        sidebar_container.pack_propagate(False)

        # Sidebar content with scrolling
        sidebar_canvas = tk.Canvas(sidebar_container, bg=self.colors['bg_secondary'], highlightthickness=0)
        sidebar_scrollbar = ttk.Scrollbar(sidebar_container, orient="vertical", command=sidebar_canvas.yview)
        self.sidebar_frame = tk.Frame(sidebar_canvas, bg=self.colors['bg_secondary'])

        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)
        sidebar_canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        sidebar_scrollbar.pack(side="right", fill="y")

        sidebar_canvas.create_window((0, 0), window=self.sidebar_frame, anchor="nw")

        # Sidebar sections
        self.create_search_section()
        self.create_filter_section()
        self.create_view_options_section()
        self.create_actions_section()

        # Update scroll region
        self.sidebar_frame.update_idletasks()
        sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))

    def create_search_section(self):
        """Create an intuitive search section."""
        # Section header
        search_header = self.create_section_header("🔍 Search Fandoms", "Find specific anime/manga fandoms")
        search_header.pack(fill=tk.X, pady=(0, 15))

        # Search input with clear placeholder effect
        search_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])
        search_frame.pack(fill=tk.X, pady=(0, 10))

        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)

        # Search entry with modern styling
        self.search_entry = ttk.Entry(search_frame,
                                     textvariable=self.search_var,
                                     style='Search.TEntry',
                                     font=('Segoe UI', 11))
        self.search_entry.pack(fill=tk.X, pady=(0, 5))

        # Search help text
        search_help = tk.Label(search_frame,
                              text="Type to search by fandom name...",
                              font=('Segoe UI', 9),
                              fg=self.colors['text_muted'],
                              bg=self.colors['bg_secondary'])
        search_help.pack(anchor='w')

        # Quick search buttons for common terms
        quick_search_frame = tk.Frame(search_frame, bg=self.colors['bg_secondary'])
        quick_search_frame.pack(fill=tk.X, pady=(10, 0))

        quick_searches = ["Naruto", "My Hero Academia", "One Piece", "Attack on Titan"]
        for i, term in enumerate(quick_searches):
            if i % 2 == 0:
                row_frame = tk.Frame(quick_search_frame, bg=self.colors['bg_secondary'])
                row_frame.pack(fill=tk.X, pady=2)

            btn = ttk.Button(row_frame,
                           text=term,
                           style='Secondary.TButton',
                           command=lambda t=term: self.quick_search(t))
            btn.pack(side=tk.LEFT if i % 2 == 0 else tk.RIGHT, padx=(0, 5 if i % 2 == 0 else 0))

    def create_filter_section(self):
        """Create intuitive filter controls."""
        # Section with clear explanation
        filter_header = self.create_section_header("⚡ Filters", "Narrow down results by criteria")
        filter_header.pack(fill=tk.X, pady=(20, 15))

        # Popularity filter with visual indicators
        self.create_filter_group("Popularity Level", [
            ("All Levels", "All"),
            ("🔥 Extremely Popular (100k+ works)", "Extremely Popular"),
            ("⭐ Very Popular (10k+ works)", "Very Popular"),
            ("📈 Popular (1k+ works)", "Popular"),
            ("📊 Moderate (100+ works)", "Moderate"),
            ("🎯 Niche (<100 works)", "Niche")
        ], "tier_var")

        # Work count filter with slider
        self.create_work_count_filter()

        # Quick filter presets
        self.create_quick_filters()

    def create_view_options_section(self):
        """Create view customization options."""
        view_header = self.create_section_header("👁 View Options", "Customize how data is displayed")
        view_header.pack(fill=tk.X, pady=(20, 15))

        # Items per page
        page_size_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])
        page_size_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(page_size_frame,
                text="Items per page:",
                font=('Segoe UI', 10),
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor='w')

        self.page_size_var = tk.StringVar(value="25")
        page_size_combo = ttk.Combobox(page_size_frame,
                                      textvariable=self.page_size_var,
                                      values=["10", "25", "50", "100"],
                                      state="readonly",
                                      width=10)
        page_size_combo.pack(anchor='w', pady=(5, 0))
        page_size_combo.bind('<<ComboboxSelected>>', self.on_page_size_change)

    def create_actions_section(self):
        """Create action buttons with clear purposes."""
        actions_header = self.create_section_header("🚀 Actions", "Export and share your data")
        actions_header.pack(fill=tk.X, pady=(20, 15))

        # Primary action button
        export_btn = ttk.Button(self.sidebar_frame,
                               text="📁 Export Current View",
                               style='Primary.TButton',
                               command=self.export_data)
        export_btn.pack(fill=tk.X, pady=(0, 10))

        # Secondary actions
        clear_btn = ttk.Button(self.sidebar_frame,
                              text="🔄 Reset All Filters",
                              style='Secondary.TButton',
                              command=self.clear_all_filters)
        clear_btn.pack(fill=tk.X, pady=(0, 5))

        refresh_btn = ttk.Button(self.sidebar_frame,
                                text="↻ Refresh Data",
                                style='Secondary.TButton',
                                command=self.refresh_data)
        refresh_btn.pack(fill=tk.X)

    def create_data_area(self, parent):
        """Create the main data display area."""
        # Data container
        data_container = tk.Frame(parent, bg=self.colors['bg_primary'])
        data_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Data area header with controls
        self.create_data_header(data_container)

        # Statistics overview cards
        self.create_overview_cards(data_container)

        # Main data table
        self.create_improved_table(data_container)

        # Pagination controls
        self.create_pagination_controls(data_container)

    def create_data_header(self, parent):
        """Create data area header with sorting and view controls."""
        header_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Title and count
        self.data_title = tk.Label(header_frame,
                                  text="Fandom Rankings",
                                  font=('Segoe UI', 16, 'bold'),
                                  bg=self.colors['bg_primary'],
                                  fg=self.colors['text_primary'])
        self.data_title.pack(side=tk.LEFT)

        # Sort controls on the right
        sort_frame = tk.Frame(header_frame, bg=self.colors['bg_primary'])
        sort_frame.pack(side=tk.RIGHT)

        tk.Label(sort_frame,
                text="Sort by:",
                font=('Segoe UI', 10),
                bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary']).pack(side=tk.LEFT, padx=(0, 10))

        self.sort_var = tk.StringVar(value="work_count")
        sort_combo = ttk.Combobox(sort_frame,
                                 textvariable=self.sort_var,
                                 values=[
                                     ("work_count", "📚 Works Count"),
                                     ("name", "📖 Name A-Z"),
                                     ("popularity_tier", "⭐ Popularity")
                                 ],
                                 state="readonly",
                                 width=15)
        sort_combo.pack(side=tk.LEFT)
        sort_combo.bind('<<ComboboxSelected>>', self.on_sort_change)

    def create_overview_cards(self, parent):
        """Create overview statistics cards."""
        cards_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        cards_frame.pack(fill=tk.X, pady=(0, 20))

        # Statistics variables
        self.total_fandoms_var = tk.StringVar(value="0")
        self.total_works_var = tk.StringVar(value="0")
        self.avg_works_var = tk.StringVar(value="0")
        self.filtered_count_var = tk.StringVar(value="0")

        # Create cards
        self.create_stat_card(cards_frame, "📚 Total Fandoms", self.total_fandoms_var, 0)
        self.create_stat_card(cards_frame, "✍️ Total Works", self.total_works_var, 1)
        self.create_stat_card(cards_frame, "📊 Average Works", self.avg_works_var, 2)
        self.create_stat_card(cards_frame, "🔍 Filtered Results", self.filtered_count_var, 3)

    def create_improved_table(self, parent):
        """Create an improved, user-friendly data table."""
        # Table container with shadow effect
        table_container = tk.Frame(parent, bg='white', relief='solid', bd=1)
        table_container.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Table frame
        table_frame = tk.Frame(table_container, bg='white')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        # Treeview with improved styling
        columns = ('rank', 'name', 'works', 'percentage', 'tier', 'actions')
        self.tree = ttk.Treeview(table_frame,
                                columns=columns,
                                show='headings',
                                style='Clean.Treeview')

        # Column definitions with clear headers
        self.tree.heading('rank', text='Rank', command=lambda: self.sort_table('rank'))
        self.tree.heading('name', text='Fandom Name', command=lambda: self.sort_table('name'))
        self.tree.heading('works', text='Works', command=lambda: self.sort_table('work_count'))
        self.tree.heading('percentage', text='Share %', command=lambda: self.sort_table('work_percentage'))
        self.tree.heading('tier', text='Popularity', command=lambda: self.sort_table('popularity_tier'))
        self.tree.heading('actions', text='Actions')

        # Improved column widths
        self.tree.column('rank', width=70, anchor='center')
        self.tree.column('name', width=350, anchor='w')
        self.tree.column('works', width=100, anchor='e')
        self.tree.column('percentage', width=80, anchor='e')
        self.tree.column('tier', width=120, anchor='center')
        self.tree.column('actions', width=100, anchor='center')

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack table and scrollbars
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Interactions
        self.tree.bind('<Double-1>', self.open_ao3_page)
        self.tree.bind('<Button-3>', self.show_context_menu)

    def create_pagination_controls(self, parent):
        """Create intuitive pagination controls."""
        pagination_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        pagination_frame.pack(fill=tk.X)

        # Pagination info
        self.pagination_info = tk.Label(pagination_frame,
                                       text="",
                                       font=('Segoe UI', 10),
                                       bg=self.colors['bg_primary'],
                                       fg=self.colors['text_secondary'])
        self.pagination_info.pack(side=tk.LEFT)

        # Pagination controls
        controls_frame = tk.Frame(pagination_frame, bg=self.colors['bg_primary'])
        controls_frame.pack(side=tk.RIGHT)

        self.prev_btn = ttk.Button(controls_frame,
                                  text="◀ Previous",
                                  style='Secondary.TButton',
                                  command=self.prev_page)
        self.prev_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.next_btn = ttk.Button(controls_frame,
                                  text="Next ▶",
                                  style='Secondary.TButton',
                                  command=self.next_page)
        self.next_btn.pack(side=tk.LEFT)

    def create_status_footer(self):
        """Create informative status footer."""
        footer_frame = tk.Frame(self.main_container, bg=self.colors['bg_secondary'], height=40)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)

        self.status_var = tk.StringVar(value="Ready to explore fandoms")
        status_label = tk.Label(footer_frame,
                               textvariable=self.status_var,
                               font=('Segoe UI', 9),
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['text_secondary'])
        status_label.pack(side=tk.LEFT, padx=20, pady=10)

        # Version info
        version_label = tk.Label(footer_frame,
                                text="AO3 Explorer v2.0",
                                font=('Segoe UI', 9),
                                bg=self.colors['bg_secondary'],
                                fg=self.colors['text_muted'])
        version_label.pack(side=tk.RIGHT, padx=20, pady=10)

    # Helper methods for UI creation
    def create_section_header(self, title, description):
        """Create a consistent section header."""
        section_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])

        title_label = tk.Label(section_frame,
                              text=title,
                              font=self.fonts['section_title'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(anchor='w')

        desc_label = tk.Label(section_frame,
                             text=description,
                             font=self.fonts['section_desc'],
                             bg=self.colors['bg_secondary'],
                             fg=self.colors['text_secondary'],
                             wraplength=300)
        desc_label.pack(anchor='w', pady=(2, 0))

        return section_frame

    def create_filter_group(self, title, options, var_name):
        """Create a filter group with radio buttons."""
        group_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])
        group_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(group_frame,
                text=title + ":",
                font=('Segoe UI', 10, 'bold'),
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))

        # Store variable
        setattr(self, var_name, tk.StringVar(value=options[0][1]))

        for display_text, value in options:
            rb = tk.Radiobutton(group_frame,
                               text=display_text,
                               variable=getattr(self, var_name),
                               value=value,
                               font=('Segoe UI', 9),
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['text_primary'],
                               selectcolor=self.colors['bg_accent'],
                               command=self.on_filter_change)
            rb.pack(anchor='w', pady=1)

    def create_work_count_filter(self):
        """Create work count filter with range."""
        count_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])
        count_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(count_frame,
                text="Minimum Works:",
                font=('Segoe UI', 10, 'bold'),
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))

        self.min_works_var = tk.StringVar(value="0")
        min_works_entry = ttk.Entry(count_frame,
                                   textvariable=self.min_works_var,
                                   font=('Segoe UI', 10),
                                   width=15)
        min_works_entry.pack(anchor='w')
        min_works_entry.bind('<KeyRelease>', self.on_filter_change)

    def create_quick_filters(self):
        """Create quick filter preset buttons."""
        quick_frame = tk.Frame(self.sidebar_frame, bg=self.colors['bg_secondary'])
        quick_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Label(quick_frame,
                text="Quick Filters:",
                font=('Segoe UI', 10, 'bold'),
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))

        presets = [
            ("Top 100", lambda: self.apply_quick_filter(min_works=1000)),
            ("Major Fandoms", lambda: self.apply_quick_filter(tier="Very Popular")),
            ("Popular Only", lambda: self.apply_quick_filter(tier="Popular"))
        ]

        for text, command in presets:
            btn = ttk.Button(quick_frame,
                           text=text,
                           style='Secondary.TButton',
                           command=command)
            btn.pack(fill=tk.X, pady=2)

    def create_stat_card(self, parent, title, variable, column):
        """Create a statistics card."""
        card_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        card_frame.grid(row=0, column=column, sticky='ew', padx=(0, 10 if column < 3 else 0))
        parent.columnconfigure(column, weight=1)

        # Card content
        content_frame = tk.Frame(card_frame, bg='white')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)

        value_label = tk.Label(content_frame,
                              textvariable=variable,
                              font=self.fonts['stat_value'],
                              bg='white',
                              fg=self.colors['primary'])
        value_label.pack()

        title_label = tk.Label(content_frame,
                              text=title,
                              font=self.fonts['stat_label'],
                              bg='white',
                              fg=self.colors['text_secondary'])
        title_label.pack()

    # Event handlers and functionality methods
    def on_search_change(self, *args):
        """Handle search changes with debouncing."""
        self.apply_filters()

    def on_filter_change(self, event=None):
        """Handle filter changes."""
        self.current_page = 1
        self.apply_filters()

    def on_sort_change(self, event=None):
        """Handle sort changes."""
        self.current_page = 1
        self.sort_and_display()

    def on_page_size_change(self, event=None):
        """Handle page size changes."""
        self.items_per_page = int(self.page_size_var.get())
        self.current_page = 1
        self.update_display()

    def quick_search(self, term):
        """Perform a quick search."""
        self.search_var.set(term)

    def apply_quick_filter(self, min_works=None, tier=None):
        """Apply a quick filter preset."""
        if min_works:
            self.min_works_var.set(str(min_works))
        if tier:
            self.tier_var.set(tier)
        self.apply_filters()

    def clear_all_filters(self):
        """Clear all filters and reset view."""
        self.search_var.set("")
        self.tier_var.set("All")
        self.min_works_var.set("0")
        self.current_page = 1
        self.apply_filters()

    def refresh_data(self):
        """Refresh the data from file."""
        self.load_data()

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

    def apply_filters(self):
        """Apply all active filters."""
        search_term = self.search_var.get().lower()
        tier_filter = self.tier_var.get()

        try:
            min_works = int(self.min_works_var.get()) if self.min_works_var.get() else 0
        except ValueError:
            min_works = 0

        self.filtered_fandoms = []
        for fandom in self.fandoms:
            # Search filter
            if search_term and search_term not in fandom['name'].lower():
                continue

            # Tier filter
            if tier_filter != "All" and fandom.get('popularity_tier', '') != tier_filter:
                continue

            # Works filter
            if fandom['work_count'] < min_works:
                continue

            self.filtered_fandoms.append(fandom)

        self.sort_and_display()

    def sort_and_display(self):
        """Sort and display the filtered data."""
        sort_key = self.sort_var.get()

        if sort_key == 'work_count':
            self.filtered_fandoms.sort(key=lambda x: x['work_count'], reverse=True)
        elif sort_key == 'name':
            self.filtered_fandoms.sort(key=lambda x: x['name'].lower())
        elif sort_key == 'popularity_tier':
            tier_order = {'Extremely Popular': 5, 'Very Popular': 4, 'Popular': 3, 'Moderate': 2, 'Niche': 1}
            self.filtered_fandoms.sort(key=lambda x: tier_order.get(x.get('popularity_tier', ''), 0), reverse=True)

        self.update_display()

    def update_display(self):
        """Update the table display and pagination."""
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
            percentage = f"{fandom.get('work_percentage', 0):.1f}%"
            tier = fandom.get('popularity_tier', 'Unknown')

            # Color coding
            tag = tier.lower().replace(' ', '_')
            self.tree.insert('', 'end', values=(rank, name, works, percentage, tier, "View"), tags=(tag,))

        # Configure tag colors
        self.tree.tag_configure('extremely_popular', background='#fef2f2', foreground='#dc2626')
        self.tree.tag_configure('very_popular', background='#fff7ed', foreground='#ea580c')
        self.tree.tag_configure('popular', background='#f0fdf4', foreground='#059669')
        self.tree.tag_configure('moderate', background='#eff6ff', foreground='#2563eb')
        self.tree.tag_configure('niche', background='#f9fafb', foreground='#6b7280')

        # Update statistics
        self.update_statistics()
        self.update_pagination_info()

    def update_statistics(self):
        """Update all statistics displays."""
        if not self.fandoms:
            return

        total_works = sum(fandom['work_count'] for fandom in self.fandoms)
        avg_works = total_works // len(self.fandoms) if self.fandoms else 0

        self.total_fandoms_var.set(f"{len(self.fandoms):,}")
        self.total_works_var.set(f"{total_works:,}")
        self.avg_works_var.set(f"{avg_works:,}")
        self.filtered_count_var.set(f"{len(self.filtered_fandoms):,}")

        # Update header stats
        self.header_stats.config(text=f"{len(self.filtered_fandoms):,} fandoms • {total_works:,} total works")

    def update_pagination_info(self):
        """Update pagination information."""
        total_items = len(self.filtered_fandoms)
        max_pages = (total_items - 1) // self.items_per_page + 1 if total_items > 0 else 1

        start_item = (self.current_page - 1) * self.items_per_page + 1
        end_item = min(start_item + self.items_per_page - 1, total_items)

        self.pagination_info.config(text=f"Showing {start_item}-{end_item} of {total_items} fandoms")

        # Update button states
        self.prev_btn.config(state='normal' if self.current_page > 1 else 'disabled')
        self.next_btn.config(state='normal' if self.current_page < max_pages else 'disabled')

    def load_data(self):
        """Load fandoms data from JSON file."""
        try:
            file_path = os.path.join(os.path.dirname(__file__), 'ao3_anime_manga_fandoms.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                self.fandoms = json.load(f)

            self.apply_filters()
            self.status_var.set(f"Loaded {len(self.fandoms):,} fandoms successfully")

        except FileNotFoundError:
            messagebox.showerror("Error", "ao3_anime_manga_fandoms.json not found!")
            self.status_var.set("Error: Data file not found")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            self.status_var.set("Error loading data")

    def sort_table(self, column):
        """Handle table column sorting."""
        if self.current_sort == column:
            self.sort_reverse = not self.sort_reverse
        else:
            self.current_sort = column
            self.sort_reverse = column in ['work_count', 'work_percentage']

        self.sort_and_display()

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
            self.status_var.set(f"Opened {fandom_name} in browser")
        else:
            messagebox.showwarning("Warning", "No URL available for this fandom")

    def show_context_menu(self, event):
        """Show context menu."""
        try:
            context_menu = tk.Menu(self.root, tearoff=0)
            context_menu.add_command(label="🌐 Open in AO3", command=self.open_ao3_page)
            context_menu.add_command(label="📝 Copy Name", command=self.copy_name)
            context_menu.add_command(label="📊 Copy Stats", command=self.copy_stats)

            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def copy_name(self):
        """Copy fandom name to clipboard."""
        selection = self.tree.selection()
        if not selection:
            return

        item = self.tree.item(selection[0])
        fandom_name = item['values'][1]
        self.root.clipboard_clear()
        self.root.clipboard_append(fandom_name)
        self.status_var.set("Fandom name copied to clipboard")

    def copy_stats(self):
        """Copy fandom statistics to clipboard."""
        selection = self.tree.selection()
        if not selection:
            return

        item = self.tree.item(selection[0])
        rank, name, works, percentage, tier, _ = item['values']
        stats_text = f"#{rank} {name} - {works} works ({percentage}) - {tier}"

        self.root.clipboard_clear()
        self.root.clipboard_append(stats_text)
        self.status_var.set("Statistics copied to clipboard")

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
                    fieldnames = ['rank', 'name', 'work_count', 'work_percentage', 'popularity_tier', 'url']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                    writer.writeheader()
                    for i, fandom in enumerate(self.filtered_fandoms, 1):
                        writer.writerow({
                            'rank': i,
                            'name': fandom['name'],
                            'work_count': fandom['work_count'],
                            'work_percentage': fandom.get('work_percentage', 0),
                            'popularity_tier': fandom.get('popularity_tier', 'Unknown'),
                            'url': fandom.get('url', '')
                        })

                messagebox.showinfo("Success", f"Exported {len(self.filtered_fandoms):,} records to {file_path}")
                self.status_var.set(f"Exported {len(self.filtered_fandoms):,} records successfully")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to export data: {str(e)}")

def main():
    root = tk.Tk()
    app = AO3FandomsAppRedesigned(root)
    root.mainloop()

if __name__ == "__main__":
    main()