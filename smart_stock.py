"""
SmartStock: Minimalist Portfolio Tracker
A production-ready desktop GUI application built using Python's built-in tkinter, ttk, csv, and os.
Implements modern design principles, strict object-oriented programming (OOP), data structures,
robust validation, and persistence layers.

Author: Antigravity AI
Date: June 14, 2026
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from typing import Dict, List, Tuple

# Hardcoded stock prices as per project specifications
STOCK_PRICES: Dict[str, float] = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "NVDA": 450.00,
    "MSFT": 380.00,
    "AMZN": 160.00
}


class PortfolioBackend:
    """
    Handles internal memory storage, data calculations, input validation,
    and reading/writing holdings from/to the CSV database.
    """

    def __init__(self, db_filepath: str) -> None:
        self.db_filepath = db_filepath
        # holdings maps stock ticker (str) -> shares (float)
        self.holdings: Dict[str, float] = {}

    def load_from_csv(self) -> Tuple[bool, str]:
        """
        Scans for the CSV file. If found, reads ticker and quantity,
        validates the schema/values, and loads them into memory.
        Returns:
            Tuple[bool, str]: (Success status, Details/error message)
        """
        if not os.path.exists(self.db_filepath):
            return False, "No pre-existing database found. Loaded empty portfolio."

        try:
            temp_holdings: Dict[str, float] = {}
            corrupt_rows = 0
            
            with open(self.db_filepath, mode="r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                
                # Check for header
                try:
                    header = next(reader)
                    # If the first row does not look like a header, process it as a regular row
                    if header and (len(header) < 2 or header[0].strip().lower() != "ticker"):
                        if len(header) >= 2:
                            ticker = header[0].strip().upper()
                            shares_str = header[1].strip()
                            if ticker in STOCK_PRICES:
                                shares = float(shares_str)
                                if shares > 0:
                                    temp_holdings[ticker] = shares
                                else:
                                    corrupt_rows += 1
                            else:
                                corrupt_rows += 1
                except StopIteration:
                    return True, "Database file is empty."

                # Process remaining rows
                for line_num, row in enumerate(reader, start=2):
                    if not row or len(row) < 2:
                        continue
                    
                    ticker = row[0].strip().upper()
                    shares_str = row[1].strip()
                    
                    if ticker not in STOCK_PRICES:
                        corrupt_rows += 1
                        continue
                    
                    try:
                        shares = float(shares_str)
                        if shares <= 0:
                            corrupt_rows += 1
                            continue
                        # If a stock is listed multiple times in CSV, aggregate it
                        temp_holdings[ticker] = temp_holdings.get(ticker, 0.0) + shares
                    except ValueError:
                        corrupt_rows += 1
                        continue
            
            self.holdings = temp_holdings
            if corrupt_rows > 0:
                return True, f"Loaded database. Skipped {corrupt_rows} invalid/corrupted records."
            return True, "Successfully loaded portfolio database."
            
        except Exception as e:
            return False, f"Failed to read portfolio database: {str(e)}"

    def save_to_csv(self) -> Tuple[bool, str]:
        """
        Saves current portfolio memory state to 'portfolio_db.csv'.
        Returns:
            Tuple[bool, str]: (Success status, Details/error message)
        """
        try:
            with open(self.db_filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Ticker", "Shares"])
                for ticker, shares in sorted(self.holdings.items()):
                    # Format float to remove unnecessary trailing zeros
                    shares_str = f"{shares:.4f}".rstrip('0').rstrip('.')
                    writer.writerow([ticker, shares_str])
            return True, "Portfolio saved to CSV database successfully."
        except Exception as e:
            return False, f"Failed to save to CSV database: {str(e)}"

    def add_or_update_position(self, ticker: str, shares_str: str) -> Tuple[bool, str]:
        """
        Intercepts inputs, performs strict validation. If input is valid,
        calculates the position value and updates the memory holdings.
        Returns:
            Tuple[bool, str]: (Success status, Detailed validation error or success description)
        """
        ticker = ticker.strip().upper()
        if not ticker:
            return False, "Stock Ticker cannot be empty. Please select or type a stock."

        if ticker not in STOCK_PRICES:
            valid_tickers = ", ".join(STOCK_PRICES.keys())
            return False, f"Unsupported stock ticker '{ticker}'. Available options are:\n{valid_tickers}"

        if not shares_str.strip():
            return False, "Shares Owned field cannot be empty. Please enter a quantity."

        try:
            shares = float(shares_str)
        except ValueError:
            return False, "Shares Owned must be a numeric value (e.g. 10 or 12.5). Characters are not allowed."

        if shares <= 0:
            return False, "Shares Owned must be a positive number greater than 0."

        # Update or add stock to memory
        self.holdings[ticker] = shares
        return True, f"Successfully updated {ticker} to {shares_str} shares."

    def delete_position(self, ticker: str) -> Tuple[bool, str]:
        """
        Removes stock position from internal memory.
        Returns:
            Tuple[bool, str]: (Success status, message)
        """
        ticker = ticker.strip().upper()
        if ticker in self.holdings:
            del self.holdings[ticker]
            return True, f"Successfully removed {ticker} position."
        return False, f"Ticker '{ticker}' is not currently in your portfolio."

    def get_portfolio_table_data(self) -> List[Tuple[str, str, str, str]]:
        """
        Calculates position balances and formats data for GUI layout.
        Returns:
            List[Tuple[str, str, str, str]]: List of formatted row tuples:
            (Ticker, Shares, Unit Price, Total Balance)
        """
        rows: List[Tuple[str, str, str, str]] = []
        for ticker, shares in sorted(self.holdings.items()):
            unit_price = STOCK_PRICES[ticker]
            position_total = shares * unit_price
            
            shares_fmt = f"{shares:.4f}".rstrip('0').rstrip('.')
            unit_price_fmt = f"${unit_price:,.2f}"
            position_total_fmt = f"${position_total:,.2f}"
            
            rows.append((ticker, shares_fmt, unit_price_fmt, position_total_fmt))
        return rows

    def get_portfolio_grand_total(self) -> float:
        """
        Calculates the grand total portfolio balance.
        Returns:
            float: Grand total investment value.
        """
        total = 0.0
        for ticker, shares in self.holdings.items():
            unit_price = STOCK_PRICES[ticker]
            total += shares * unit_price
        return total


class ModernButton(tk.Button):
    """
    A custom Tkinter Button styled with modern flat design guidelines,
    hover micro-animations, custom cursor, and padding.
    """

    def __init__(
        self,
        parent,
        text: str,
        bg_color: str,
        active_bg: str,
        fg_color: str = "#FFFFFF",
        command=None,
        **kwargs
    ) -> None:
        super().__init__(
            parent,
            text=text,
            bg=bg_color,
            fg=fg_color,
            activebackground=active_bg,
            activeforeground=fg_color,
            font=("Segoe UI Semibold", 10),
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=command,
            **kwargs
        )
        self.bg_color = bg_color
        self.active_bg = active_bg
        
        self.bind("<Enter>", self._on_hover_enter)
        self.bind("<Leave>", self._on_hover_leave)

    def _on_hover_enter(self, event) -> None:
        self.config(bg=self.active_bg)

    def _on_hover_leave(self, event) -> None:
        self.config(bg=self.bg_color)


class PortfolioApp(tk.Tk):
    """
    The main GUI Desktop window. Handles layout creation, event binding,
    error dialog popups, style configuration, and links to the logic backend.
    """

    def __init__(self, backend: PortfolioBackend) -> None:
        super().__init__()
        self.backend = backend
        
        # Configure Window Metadata
        self.title("SmartStock: Minimalist Portfolio Tracker")
        self.configure(bg="#F4F6F9")  # Flat soft grey-blue background
        
        # Set geometry and center the screen
        self.window_width = 820
        self.window_height = 580
        self._center_window()
        self.minsize(780, 520)
        
        # Define Styling Theme & Colors
        self.color_primary = "#1A73E8"      # Google blue
        self.color_primary_hover = "#1557B0"
        self.color_success = "#0F9D58"      # Google green
        self.color_success_hover = "#0B7A44"
        self.color_danger = "#D93025"       # Soft red
        self.color_danger_hover = "#C1251A"
        self.color_dark_bg = "#1F2937"      # Tailwind Slate-800
        
        self._setup_styles()
        self._build_ui()
        
        # Automatic database load on bootup
        self._load_database_on_boot()

    def _center_window(self) -> None:
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - self.window_width) // 2
        y = (screen_height - self.window_height) // 2
        self.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

    def _setup_styles(self) -> None:
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        
        # TFrame styling
        self.style.configure("TFrame", background="#F4F6F9")
        self.style.configure("Card.TFrame", background="#FFFFFF")
        
        # Label Styling
        self.style.configure("Header.TLabel", background=self.color_dark_bg, foreground="#FFFFFF", font=("Segoe UI Semibold", 16))
        self.style.configure("Subtitle.TLabel", background=self.color_dark_bg, foreground="#9CA3AF", font=("Segoe UI", 9))
        self.style.configure("CardTitle.TLabel", background="#FFFFFF", foreground="#111827", font=("Segoe UI Semibold", 12))
        self.style.configure("FormLabel.TLabel", background="#FFFFFF", foreground="#4B5563", font=("Segoe UI Semibold", 10))
        self.style.configure("GrandTotal.TLabel", background="#FFFFFF", foreground="#111827", font=("Segoe UI Semibold", 14))
        
        # Treeview styling
        self.style.configure("Treeview",
                             background="#FFFFFF",
                             foreground="#333333",
                             rowheight=32,
                             fieldbackground="#FFFFFF",
                             font=("Segoe UI", 10),
                             borderwidth=0)
        self.style.map("Treeview",
                       background=[("selected", "#E8F0FE")],
                       foreground=[("selected", "#1A73E8")])
                       
        # Style headings
        self.style.configure("Treeview.Heading",
                             background="#F3F4F6",
                             foreground="#1F2937",
                             font=("Segoe UI Semibold", 10),
                             relief="flat",
                             borderwidth=0,
                             pady=6)
        self.style.map("Treeview.Heading",
                       background=[("active", "#E5E7EB")])

        # Combobox & Entry styles
        self.style.configure("TCombobox", padding=6, font=("Segoe UI", 10))
        self.style.configure("TEntry", padding=6, font=("Segoe UI", 10))

    def _build_ui(self) -> None:
        # 1. HEADER SECTION
        self.header_frame = tk.Frame(self, bg=self.color_dark_bg, height=70)
        self.header_frame.pack(fill=tk.X, side=tk.TOP)
        self.header_frame.pack_propagate(False)
        
        title_label = ttk.Label(self.header_frame, text="SmartStock: Minimalist Portfolio Tracker", style="Header.TLabel")
        title_label.pack(anchor=tk.W, padx=20, pady=(12, 0))
        
        subtitle_label = ttk.Label(self.header_frame, text="Real-time share ledger, position valuations, and local CSV persistence", style="Subtitle.TLabel")
        subtitle_label.pack(anchor=tk.W, padx=20, pady=(2, 10))
        
        # Main body container split
        self.main_container = ttk.Frame(self, style="TFrame")
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 2. LEFT HAND - MANAGEMENT CARD PANEL
        self.left_card = tk.Frame(self.main_container, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightcolor="#E5E7EB", highlightthickness=1)
        self.left_card.pack(side=tk.LEFT, fill=tk.BOTH, width=280, padx=(0, 10))
        self.left_card.pack_propagate(False)
        
        card_title = ttk.Label(self.left_card, text="Manage Position", style="CardTitle.TLabel")
        card_title.pack(anchor=tk.W, padx=20, pady=(20, 15))
        
        # Form field - Stock Ticker selection
        ticker_lbl = ttk.Label(self.left_card, text="Stock Ticker", style="FormLabel.TLabel")
        ticker_lbl.pack(anchor=tk.W, padx=20, pady=(5, 2))
        
        # Dropdown list of valid stock tickers, but also supports typing custom text
        self.ticker_combobox = ttk.Combobox(self.left_card, values=list(STOCK_PRICES.keys()), style="TCombobox")
        self.ticker_combobox.pack(fill=tk.X, padx=20, pady=(0, 15))
        self.ticker_combobox.set("Select or type ticker...")
        # Bind focus clean helper
        self.ticker_combobox.bind("<FocusIn>", lambda e: self._clear_placeholder(self.ticker_combobox, "Select or type ticker..."))
        
        # Form field - Shares quantity
        shares_lbl = ttk.Label(self.left_card, text="Shares Owned", style="FormLabel.TLabel")
        shares_lbl.pack(anchor=tk.W, padx=20, pady=(5, 2))
        
        self.shares_entry = ttk.Entry(self.left_card, style="TEntry")
        self.shares_entry.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Action Buttons
        self.btn_confirm = ModernButton(
            self.left_card,
            text="Confirm Entry",
            bg_color=self.color_primary,
            active_bg=self.color_primary_hover,
            command=self._on_confirm_click
        )
        self.btn_confirm.pack(fill=tk.X, padx=20, pady=(5, 10))
        
        self.btn_remove = ModernButton(
            self.left_card,
            text="Remove Position",
            bg_color=self.color_danger,
            active_bg=self.color_danger_hover,
            command=self._on_remove_click
        )
        self.btn_remove.pack(fill=tk.X, padx=20, pady=5)
        
        # Reference Price Table inside Left Panel
        ref_title = ttk.Label(self.left_card, text="Reference Prices ($)", style="CardTitle.TLabel")
        ref_title.pack(anchor=tk.W, padx=20, pady=(25, 5))
        
        ref_frame = tk.Frame(self.left_card, bg="#F9FAFB", highlightbackground="#F3F4F6", highlightthickness=1)
        ref_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Generate clean key-value price pairs
        for idx, (ticker, price) in enumerate(STOCK_PRICES.items()):
            row_frame = tk.Frame(ref_frame, bg="#F9FAFB")
            row_frame.pack(fill=tk.X, padx=10, pady=3)
            
            lbl_ticker = tk.Label(row_frame, text=ticker, font=("Segoe UI Semibold", 9), fg="#4B5563", bg="#F9FAFB")
            lbl_ticker.pack(side=tk.LEFT)
            
            lbl_price = tk.Label(row_frame, text=f"${price:.2f}", font=("Segoe UI", 9), fg="#111827", bg="#F9FAFB")
            lbl_price.pack(side=tk.RIGHT)
            
        # 3. RIGHT HAND - HOLDINGS LEDGER TABLE CARD
        self.right_card = tk.Frame(self.main_container, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightcolor="#E5E7EB", highlightthickness=1)
        self.right_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Grid layout for table title and table view
        ledger_title = ttk.Label(self.right_card, text="Holdings Ledger", style="CardTitle.TLabel")
        ledger_title.pack(anchor=tk.W, padx=20, pady=(20, 15))
        
        # Treeview Frame containing Scrollbar
        table_container = ttk.Frame(self.right_card, style="TFrame")
        table_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # Construct Treeview
        columns = ("ticker", "shares", "price", "total")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", selectmode="browse")
        
        # Scrollbar configuration
        scrollbar = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.heading("ticker", text="Stock Ticker", anchor=tk.W)
        self.tree.heading("shares", text="Shares Owned", anchor=tk.E)
        self.tree.heading("price", text="Unit Price ($)", anchor=tk.E)
        self.tree.heading("total", text="Total Position Balance ($)", anchor=tk.E)
        
        self.tree.column("ticker", anchor=tk.W, width=110, minwidth=80)
        self.tree.column("shares", anchor=tk.E, width=120, minwidth=80)
        self.tree.column("price", anchor=tk.E, width=120, minwidth=80)
        self.tree.column("total", anchor=tk.E, width=160, minwidth=110)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind Treeview selection to load input box
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_selection_changed)
        
        # Configure row colors tags
        self.tree.tag_configure("evenrow", background="#FFFFFF")
        self.tree.tag_configure("oddrow", background="#F9FAFB")
        
        # 4. FOOTER SUMMARY SECTION
        self.footer_card = tk.Frame(self, bg="#FFFFFF", highlightbackground="#E5E7EB", highlightcolor="#E5E7EB", highlightthickness=1)
        self.footer_card.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=(0, 20))
        
        self.btn_save = ModernButton(
            self.footer_card,
            text="Save to CSV Database",
            bg_color=self.color_success,
            active_bg=self.color_success_hover,
            command=self._on_save_click
        )
        self.btn_save.pack(side=tk.LEFT, padx=20, pady=15)
        
        self.lbl_grand_total = ttk.Label(
            self.footer_card,
            text="Total Portfolio Value: $0.00",
            style="GrandTotal.TLabel"
        )
        self.lbl_grand_total.pack(side=tk.RIGHT, padx=20, pady=15)

    def _clear_placeholder(self, widget: ttk.Combobox, placeholder: str) -> None:
        if widget.get() == placeholder:
            widget.set("")

    def _load_database_on_boot(self) -> None:
        """Runs immediately on startup to load CSV data and refresh interface."""
        success, message = self.backend.load_from_csv()
        if success:
            self.refresh_ui()
            # Show small tray status message if desired, or silently load
        else:
            # If no CSV exists, starts empty. If corrupted, display error
            if "No pre-existing database" not in message:
                messagebox.showwarning("Database Warning", message)
            self.refresh_ui()

    def _on_confirm_click(self) -> None:
        ticker = self.ticker_combobox.get()
        # Clean default dropdown placeholder text
        if ticker == "Select or type ticker...":
            ticker = ""
            
        shares_str = self.shares_entry.get()
        
        # Call Backend validation layer
        success, message = self.backend.add_or_update_position(ticker, shares_str)
        
        if success:
            # Clear input forms on success
            self.ticker_combobox.set("Select or type ticker...")
            self.shares_entry.delete(0, tk.END)
            self.focus_set()  # Unfocus inputs
            
            # Recalculate totals and refresh GUI
            self.refresh_ui()
        else:
            # Visual popup error alert window
            messagebox.showerror("Input Validation Error", message)

    def _on_remove_click(self) -> None:
        ticker = self.ticker_combobox.get().strip().upper()
        if ticker == "SELECT OR TYPE TICKER...":
            ticker = ""
            
        if not ticker:
            messagebox.showwarning("Selection Warning", "Please select a holding from the table or type a ticker to remove.")
            return
            
        success, message = self.backend.delete_position(ticker)
        
        if success:
            self.ticker_combobox.set("Select or type ticker...")
            self.shares_entry.delete(0, tk.END)
            self.focus_set()
            self.refresh_ui()
        else:
            messagebox.showerror("Removal Error", message)

    def _on_save_click(self) -> None:
        success, message = self.backend.save_to_csv()
        if success:
            messagebox.showinfo("Database Save Successful", message)
        else:
            messagebox.showerror("Database Save Failed", message)

    def _on_tree_selection_changed(self, event) -> None:
        selected_items = self.tree.selection()
        if not selected_items:
            return
            
        item_id = selected_items[0]
        values = self.tree.item(item_id, "values")
        if values and len(values) >= 2:
            ticker = values[0]
            shares = values[1]
            self.ticker_combobox.set(ticker)
            self.shares_entry.delete(0, tk.END)
            self.shares_entry.insert(0, shares)

    def refresh_ui(self) -> None:
        """
        Clears the Treeview table, retrieves current memory state,
        recalculates grand total value, and updates the view interface.
        """
        # Clear Treeview
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        # Repopulate Treeview rows with alternate colors
        rows = self.backend.get_portfolio_table_data()
        for idx, row_data in enumerate(rows):
            tag_name = "evenrow" if idx % 2 == 0 else "oddrow"
            self.tree.insert("", "end", values=row_data, tags=(tag_name,))
            
        # Update grand total value label
        grand_total = self.backend.get_portfolio_grand_total()
        self.lbl_grand_total.config(text=f"Total Portfolio Value: ${grand_total:,.2f}")


if __name__ == "__main__":
    # Create the db relative to where this app script resides
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "portfolio_db.csv")
    
    # Instantiate Backend and Frontend Layers
    portfolio_backend = PortfolioBackend(db_filepath=db_path)
    app = PortfolioApp(backend=portfolio_backend)
    
    # Start UI Event Loop
    app.mainloop()
