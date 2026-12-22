# -*- coding: utf-8 -*-
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from itertools import combinations
import tkinter as tk
from tkinter import ttk, messagebox
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

class StockTradingRuleAnalyzer:
    def __init__(self):
        self.df = None
        self.rules_results = []
        self.delta = 0.5  # Minimum meaningful difference (%)
        self.alpha = 0.05  # Significance level
        self.z_critical = 1.64  # One-sided test

    def download_data(self, ticker, start_date, end_date):
        """Download stock data using yfinance"""
        print(f"Downloading data for {ticker}...")
        self.df = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True)

        # Flatten column names if MultiIndex
        if isinstance(self.df.columns, pd.MultiIndex):
            self.df.columns = self.df.columns.get_level_values(0)

        # Reset index to make date a column
        self.df = self.df.reset_index()

        print(f"Downloaded {len(self.df)} trading days")
        return self.df

    def calculate_ma(self, period):
        """Calculate Moving Average"""
        return self.df['Close'].rolling(window=period).mean()

    def calculate_kd(self):
        """Calculate KD indicator (Stochastic Oscillator)"""
        low_min = self.df['Low'].rolling(window=9).min()
        high_max = self.df['High'].rolling(window=9).max()

        rsv = 100 * (self.df['Close'] - low_min) / (high_max - low_min)

        k = rsv.ewm(com=2, adjust=False).mean()
        d = k.ewm(com=2, adjust=False).mean()

        return k, d

    def calculate_rsi(self, period=14):
        """Calculate RSI indicator"""
        delta = self.df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    def prepare_features(self, use_kd=True):
        """Calculate all technical indicators and conditions"""
        print("Calculating technical indicators...")

        # Calculate indicators
        self.df['MA5'] = self.calculate_ma(5)
        self.df['MA20'] = self.calculate_ma(20)

        if use_kd:
            kd_k, kd_d = self.calculate_kd()
            self.df['KD_K'] = kd_k
            self.df['KD_D'] = kd_d
        else:
            self.df['RSI'] = self.calculate_rsi(14)

        # Calculate volume moving average
        self.df['Volume_MA5'] = self.df['Volume'].rolling(window=5).mean()

        # Calculate next-day return (%)
        self.df['Next_Return'] = ((self.df['Close'].shift(-1) - self.df['Close']) / self.df['Close']) * 100

        # Remove NaN values first to ensure all comparisons have aligned data
        self.df = self.df.dropna().reset_index(drop=True)

        # Define Boolean conditions (after dropna to ensure alignment)
        self.df['C1'] = (self.df['MA5'].values > self.df['MA20'].values).astype(int)  # Short-term uptrend

        if use_kd:
            self.df['C2'] = (self.df['KD_K'].values > self.df['KD_D'].values).astype(int)  # Golden cross
        else:
            self.df['C2'] = (self.df['RSI'].values > 50).astype(int)  # RSI bullish

        self.df['C3'] = (self.df['Volume'].values > self.df['Volume_MA5'].values).astype(int)  # Volume increase

        print(f"Prepared {len(self.df)} valid trading days")

    def generate_candidate_rules(self, min_support=0.01):
        """Generate candidate rules using Apriori algorithm"""
        print("Generating candidate rules...")

        # Prepare transaction data
        transactions = []
        for idx, row in self.df.iterrows():
            transaction = []
            if row['C1'] == 1:
                transaction.append('C1')
            if row['C2'] == 1:
                transaction.append('C2')
            if row['C3'] == 1:
                transaction.append('C3')
            if len(transaction) > 0:
                transactions.append(transaction)

        # Create binary matrix
        te = TransactionEncoder()
        te_ary = te.fit(transactions).transform(transactions)
        df_binary = pd.DataFrame(te_ary, columns=te.columns_)

        # Apply Apriori
        frequent_itemsets = apriori(df_binary, min_support=min_support, use_colnames=True)

        # Generate all possible rules (individual and combinations)
        rules = []
        for i in range(1, 4):  # 1 to 3 conditions
            for combo in combinations(['C1', 'C2', 'C3'], i):
                rules.append(list(combo))

        print(f"Generated {len(rules)} candidate rules")
        return rules

    def evaluate_rule(self, conditions):
        """Evaluate a single rule using statistical hypothesis testing"""
        # Create mask for covered group (days satisfying the rule)
        mask = np.ones(len(self.df), dtype=bool)
        for cond in conditions:
            mask = mask & (self.df[cond].values == 1)

        # Covered group
        covered_returns = self.df.loc[mask, 'Next_Return']
        n1 = len(covered_returns)
        mu = covered_returns.mean() if n1 > 0 else 0
        s1 = covered_returns.std() if n1 > 0 else 0

        # Non-covered group
        non_covered_returns = self.df.loc[~mask, 'Next_Return']
        n2 = len(non_covered_returns)
        mu_prime = non_covered_returns.mean() if n2 > 0 else 0
        s2 = non_covered_returns.std() if n2 > 0 else 0

        # Calculate Z-statistic
        if n1 > 0 and n2 > 0 and (s1**2/n1 + s2**2/n2) > 0:
            z_value = (mu - mu_prime - self.delta) / np.sqrt(s1**2/n1 + s2**2/n2)
        else:
            z_value = 0

        # Determine if rule is significant
        is_significant = z_value > self.z_critical

        return {
            'rule': ' & '.join(conditions),
            'n1': n1,
            'n2': n2,
            'mu': mu,
            'mu_prime': mu_prime,
            's1': s1,
            's2': s2,
            'z_value': z_value,
            'significant': 'Yes' if is_significant else 'No'
        }

    def analyze_all_rules(self):
        """Analyze all candidate rules"""
        print("\nEvaluating rules with statistical hypothesis testing...")

        candidate_rules = self.generate_candidate_rules()
        self.rules_results = []

        for rule_conditions in candidate_rules:
            result = self.evaluate_rule(rule_conditions)
            self.rules_results.append(result)
            print(f"Rule {result['rule']}: �={result['mu']:.3f}%, �'={result['mu_prime']:.3f}%, Z={result['z_value']:.3f}, Significant={result['significant']}")

        return self.rules_results

    def get_results_dataframe(self):
        """Return results as a pandas DataFrame"""
        return pd.DataFrame(self.rules_results)


class StockTradingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Statistics-Based Stock Trading Rule Analyzer")
        self.root.geometry("1200x700")

        self.analyzer = StockTradingRuleAnalyzer()

        self.create_widgets()

    def create_widgets(self):
        # Input Frame
        input_frame = ttk.LabelFrame(self.root, text="Input Parameters", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Stock ticker
        ttk.Label(input_frame, text="Stock Ticker (Taiwan):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.ticker_entry = ttk.Entry(input_frame, width=20)
        self.ticker_entry.insert(0, "2330.TW")  # TSMC as default
        self.ticker_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        # Start date
        ttk.Label(input_frame, text="Start Date (YYYY-MM-DD):").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.start_date_entry = ttk.Entry(input_frame, width=20)
        default_start = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d")
        self.start_date_entry.insert(0, default_start)
        self.start_date_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)

        # End date
        ttk.Label(input_frame, text="End Date (YYYY-MM-DD):").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.end_date_entry = ttk.Entry(input_frame, width=20)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.end_date_entry.grid(row=0, column=5, sticky="w", padx=5, pady=5)

        # Indicator choice
        ttk.Label(input_frame, text="Indicator:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.indicator_var = tk.StringVar(value="KD")
        ttk.Radiobutton(input_frame, text="KD", variable=self.indicator_var, value="KD").grid(row=1, column=1, sticky="w")
        ttk.Radiobutton(input_frame, text="RSI", variable=self.indicator_var, value="RSI").grid(row=1, column=2, sticky="w")

        # Analyze button
        self.analyze_btn = ttk.Button(input_frame, text="Analyze", command=self.run_analysis)
        self.analyze_btn.grid(row=1, column=5, padx=5, pady=5)

        # Results Frame
        results_frame = ttk.LabelFrame(self.root, text="Analysis Results", padding=10)
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Create Treeview for results
        columns = ('Rule', 'n1', 'n2', 'μ (%)', "μ' (%)", 'Z-value', 'Significant')
        self.tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=20)

        # Set column headings with proper display names
        column_headings = {
            'Rule': 'Rule',
            'n1': 'n1',
            'n2': 'n2',
            'μ (%)': 'μ (%)',
            "μ' (%)": "μ' (%)",
            'Z-value': 'Z-value',
            'Significant': 'Significant'
        }

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor='center')

        # Add scrollbar
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Status bar
        self.status_label = ttk.Label(self.root, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)

    def run_analysis(self):
        try:
            self.status_label.config(text="Analyzing...")
            self.root.update()

            # Get inputs
            ticker = self.ticker_entry.get()
            start_date = self.start_date_entry.get()
            end_date = self.end_date_entry.get()
            use_kd = (self.indicator_var.get() == "KD")

            # Download data
            self.analyzer.download_data(ticker, start_date, end_date)

            # Prepare features
            self.analyzer.prepare_features(use_kd=use_kd)

            # Analyze rules
            results = self.analyzer.analyze_all_rules()

            # Clear previous results
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Display results
            for result in results:
                values = (
                    result['rule'],
                    result['n1'],
                    result['n2'],
                    f"{result['mu']:.3f}",
                    f"{result['mu_prime']:.3f}",
                    f"{result['z_value']:.3f}",
                    result['significant']
                )

                # Highlight significant rules
                tag = 'significant' if result['significant'] == 'Yes' else ''
                self.tree.insert('', 'end', values=values, tags=(tag,))

            # Configure tag
            self.tree.tag_configure('significant', background='lightgreen')

            # Count significant rules
            significant_count = sum(1 for r in results if r['significant'] == 'Yes')
            self.status_label.config(text=f"Analysis complete. Found {significant_count} significant rules out of {len(results)} total rules.")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_label.config(text="Error occurred")


if __name__ == "__main__":
    root = tk.Tk()
    app = StockTradingGUI(root)
    root.mainloop()
