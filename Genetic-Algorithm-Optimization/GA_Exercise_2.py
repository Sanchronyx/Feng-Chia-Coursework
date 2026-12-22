import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')


class RFHyperparameterGA:
    def __init__(self, X_train, X_test, y_train, y_test, population_size, crossover_rate, mutation_rate):
        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test
        self.population_size = population_size
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate

        # Hyperparameter ranges
        self.param_ranges = {
            'n_estimators': (10, 200),      # Number of trees
            'max_depth': (3, 30),            # Maximum depth
            'min_samples_split': (2, 20),    # Min samples to split
            'min_samples_leaf': (1, 10)      # Min samples at leaf
        }

        self.population = []
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.generation = 0
        self.best_individual = None
        self.best_fitness = 0
        self.is_running = False
        self.fitness_cache = {}  # Cache fitness evaluations

    def initialize_population(self):
        """Create initial random population of hyperparameters"""
        self.population = []
        for _ in range(self.population_size):
            chromosome = {
                'n_estimators': random.randint(*self.param_ranges['n_estimators']),
                'max_depth': random.randint(*self.param_ranges['max_depth']),
                'min_samples_split': random.randint(*self.param_ranges['min_samples_split']),
                'min_samples_leaf': random.randint(*self.param_ranges['min_samples_leaf'])
            }
            self.population.append(chromosome)

    def calculate_fitness(self, chromosome):
        """Calculate fitness using cross-validation accuracy with caching"""
        # Create hashable key from chromosome
        key = tuple(sorted(chromosome.items()))

        # Return cached fitness if available
        if key in self.fitness_cache:
            return self.fitness_cache[key]

        try:
            rf = RandomForestClassifier(
                n_estimators=chromosome['n_estimators'],
                max_depth=chromosome['max_depth'],
                min_samples_split=chromosome['min_samples_split'],
                min_samples_leaf=chromosome['min_samples_leaf'],
                random_state=42,
                n_jobs=-1
            )

            # Use 2-fold cross-validation for speed (reduced from 3)
            scores = cross_val_score(rf, self.X_train, self.y_train, cv=2, scoring='accuracy')
            fitness = scores.mean()

            # Cache the result
            self.fitness_cache[key] = fitness
            return fitness
        except:
            return 0.0

    def selection(self, fitness_scores):
        """Tournament selection using pre-computed fitness scores"""
        tournament_size = 3
        selected = []

        for _ in range(self.population_size):
            tournament_indices = random.sample(range(self.population_size), tournament_size)
            winner_idx = max(tournament_indices, key=lambda i: fitness_scores[i])
            selected.append(self.population[winner_idx].copy())

        return selected

    def crossover(self, parent1, parent2):
        """Uniform crossover for hyperparameters"""
        if random.random() < self.crossover_rate:
            child1 = {}
            child2 = {}
            for param in parent1.keys():
                if random.random() < 0.5:
                    child1[param] = parent1[param]
                    child2[param] = parent2[param]
                else:
                    child1[param] = parent2[param]
                    child2[param] = parent1[param]
            return child1, child2
        else:
            return parent1.copy(), parent2.copy()

    def mutate(self, chromosome):
        """Random mutation of hyperparameters"""
        mutated = chromosome.copy()
        for param, (min_val, max_val) in self.param_ranges.items():
            if random.random() < self.mutation_rate:
                mutated[param] = random.randint(min_val, max_val)
        return mutated

    def evolve(self):
        """Run one generation of evolution"""
        # Calculate fitness for all individuals (only once, uses cache)
        fitness_scores = [self.calculate_fitness(ind) for ind in self.population]

        # Track statistics
        best_fitness = max(fitness_scores)
        avg_fitness = sum(fitness_scores) / len(fitness_scores)
        best_idx = fitness_scores.index(best_fitness)

        if best_fitness > self.best_fitness:
            self.best_individual = self.population[best_idx].copy()
            self.best_fitness = best_fitness

        self.best_fitness_history.append(best_fitness)
        self.avg_fitness_history.append(avg_fitness)

        # Selection with pre-computed fitness
        selected = self.selection(fitness_scores)

        # Crossover and mutation
        new_population = []
        for i in range(0, self.population_size, 2):
            parent1 = selected[i]
            parent2 = selected[i + 1] if i + 1 < self.population_size else selected[i]

            child1, child2 = self.crossover(parent1, parent2)
            child1 = self.mutate(child1)
            child2 = self.mutate(child2)

            new_population.append(child1)
            if len(new_population) < self.population_size:
                new_population.append(child2)

        self.population = new_population
        self.generation += 1

        return self.best_individual, best_fitness, avg_fitness


class GAGui:
    def __init__(self, root):
        self.root = root
        self.root.title("GA for Random Forest Hyperparameter Optimization")
        self.root.geometry("1400x900")

        # Load dataset
        self.load_data()

        self.ga = None
        self.running = False
        self.original_results = None
        self.grid_results = None
        self.ga_results = None

        self.setup_ui()

    def load_data(self):
        """Load and split the digits dataset"""
        digits = load_digits()
        self.X = digits.data
        self.y = digits.target

        # Split: 70% train, 30% test
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=0.3, random_state=42, stratify=self.y
        )

    def setup_ui(self):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tab 1: GA Configuration and Running
        self.tab1 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text="GA Optimization")
        self.setup_ga_tab()

        # Tab 2: Results Comparison
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2, text="Results Comparison")
        self.setup_results_tab()

    def setup_ga_tab(self):
        # Left panel - Controls
        left_frame = ttk.Frame(self.tab1, padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Dataset info
        info_frame = ttk.LabelFrame(left_frame, text="Dataset Info", padding="10")
        info_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(info_frame, text=f"Total samples: {len(self.X)}").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(info_frame, text=f"Train samples: {len(self.X_train)}").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(info_frame, text=f"Test samples: {len(self.X_test)}").grid(row=2, column=0, sticky=tk.W)
        ttk.Label(info_frame, text=f"Classes: 10 (digits 0-9)").grid(row=3, column=0, sticky=tk.W)

        # GA Parameters
        ttk.Label(left_frame, text="Population Size:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.pop_size_var = tk.StringVar(value="15")
        ttk.Entry(left_frame, textvariable=self.pop_size_var, width=30).grid(row=1, column=1, pady=5)

        ttk.Label(left_frame, text="Crossover Rate:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.crossover_var = tk.StringVar(value="0.8")
        ttk.Entry(left_frame, textvariable=self.crossover_var, width=30).grid(row=2, column=1, pady=5)

        ttk.Label(left_frame, text="Mutation Rate:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.mutation_var = tk.StringVar(value="0.2")
        ttk.Entry(left_frame, textvariable=self.mutation_var, width=30).grid(row=3, column=1, pady=5)

        ttk.Label(left_frame, text="Max Generations:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.max_gen_var = tk.StringVar(value="20")
        ttk.Entry(left_frame, textvariable=self.max_gen_var, width=30).grid(row=4, column=1, pady=5)

        # Buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)

        self.start_button = ttk.Button(button_frame, text="Start GA", command=self.start_ga)
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_ga, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=1, padx=5)

        ttk.Button(button_frame, text="Run Grid Search", command=self.run_grid_search).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="Run Original", command=self.run_original).grid(row=0, column=3, padx=5)

        # Status display
        status_frame = ttk.LabelFrame(left_frame, text="GA Status", padding="10")
        status_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        ttk.Label(status_frame, text="Generation:").grid(row=0, column=0, sticky=tk.W)
        self.gen_label = ttk.Label(status_frame, text="0", font=('Arial', 10, 'bold'))
        self.gen_label.grid(row=0, column=1, sticky=tk.W, padx=5)

        ttk.Label(status_frame, text="Best Fitness (CV Acc):").grid(row=1, column=0, sticky=tk.W)
        self.best_fitness_label = ttk.Label(status_frame, text="0.000", font=('Arial', 10, 'bold'))
        self.best_fitness_label.grid(row=1, column=1, sticky=tk.W, padx=5)

        ttk.Label(status_frame, text="Avg Fitness:").grid(row=2, column=0, sticky=tk.W)
        self.avg_fitness_label = ttk.Label(status_frame, text="0.000", font=('Arial', 10, 'bold'))
        self.avg_fitness_label.grid(row=2, column=1, sticky=tk.W, padx=5)

        # Best hyperparameters
        best_params_frame = ttk.LabelFrame(left_frame, text="Best Hyperparameters", padding="10")
        best_params_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        self.best_params_text = tk.Text(best_params_frame, width=40, height=6, font=('Courier', 9))
        self.best_params_text.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Log
        log_frame = ttk.LabelFrame(left_frame, text="Log", padding="10")
        log_frame.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        self.log_text = scrolledtext.ScrolledText(log_frame, width=40, height=10)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Right panel - Plot
        right_frame = ttk.Frame(self.tab1, padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Configure grid weights
        self.tab1.columnconfigure(1, weight=1)
        self.tab1.rowconfigure(0, weight=1)
        left_frame.rowconfigure(8, weight=1)
        log_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)

    def setup_results_tab(self):
        # Create frames for metrics and confusion matrices
        main_frame = ttk.Frame(self.tab2, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Metrics comparison table
        metrics_frame = ttk.LabelFrame(main_frame, text="Performance Metrics Comparison", padding="10")
        metrics_frame.pack(fill=tk.X, pady=10)

        # Create table
        columns = ('Method', 'Accuracy', 'Precision', 'Recall', 'F1-Score')
        self.metrics_tree = ttk.Treeview(metrics_frame, columns=columns, show='headings', height=4)

        for col in columns:
            self.metrics_tree.heading(col, text=col)
            self.metrics_tree.column(col, width=150, anchor=tk.CENTER)

        self.metrics_tree.pack(fill=tk.X)

        # Confusion matrices
        cm_frame = ttk.LabelFrame(main_frame, text="Confusion Matrices", padding="10")
        cm_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.fig_cm, self.axes_cm = plt.subplots(1, 3, figsize=(15, 4))
        self.canvas_cm = FigureCanvasTkAgg(self.fig_cm, master=cm_frame)
        self.canvas_cm.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Discussion text area
        discussion_frame = ttk.LabelFrame(main_frame, text="Discussion", padding="10")
        discussion_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.discussion_text = scrolledtext.ScrolledText(discussion_frame, width=120, height=8, wrap=tk.WORD)
        self.discussion_text.pack(fill=tk.BOTH, expand=True)

        # Add initial discussion template
        discussion = """Discussion: GA vs Grid Search for Hyperparameter Optimization

1. Effectiveness: Compare the test accuracy of GA-optimized parameters vs Grid Search vs Original parameters.

2. Efficiency: GA can explore the hyperparameter space more efficiently than exhaustive Grid Search,
   especially when the search space is large. Grid Search tests all combinations, while GA uses
   evolutionary strategies to converge towards optimal solutions.

3. Computational Cost: Grid Search may take longer for large parameter spaces, while GA can find
   good solutions with fewer evaluations by focusing on promising regions of the search space.

4. Results Analysis: Based on the metrics table and confusion matrices above, analyze:
   - Which method achieved the best accuracy, precision, recall, and F1-score?
   - Are there significant differences in the confusion matrices?
   - Did GA successfully improve upon the original parameters?
   - How does GA compare to Grid Search in terms of final performance?

5. Conclusion: Discuss whether GA is an effective approach for finding optimal RF hyperparameters
   and whether it provides advantages over traditional Grid Search for this dataset.
"""
        self.discussion_text.insert('1.0', discussion)

    def log(self, message):
        """Add message to log - thread-safe"""
        try:
            if self.log_text.winfo_exists():
                self.log_text.insert(tk.END, message + "\n")
                self.log_text.see(tk.END)
        except:
            pass  # Widget was destroyed or doesn't exist

    def update_plot(self):
        """Update the fitness plot"""
        self.ax.clear()

        if self.ga and len(self.ga.best_fitness_history) > 0:
            generations = range(1, len(self.ga.best_fitness_history) + 1)
            self.ax.plot(generations, self.ga.best_fitness_history, 'b-',
                        label='Best Fitness', linewidth=2, marker='o')
            self.ax.plot(generations, self.ga.avg_fitness_history, 'r--',
                        label='Average Fitness', linewidth=2, marker='s')
            self.ax.set_xlabel('Generation', fontsize=12)
            self.ax.set_ylabel('Fitness (CV Accuracy)', fontsize=12)
            self.ax.set_title('GA Convergence - Fitness Evolution', fontsize=14, fontweight='bold')
            self.ax.legend(fontsize=10)
            self.ax.grid(True, alpha=0.3)
            self.ax.set_ylim([0, 1.0])

        self.canvas.draw()

    def update_best_params_display(self):
        """Update best hyperparameters display"""
        if self.ga and self.ga.best_individual:
            params_text = "Best Hyperparameters:\n" + "-" * 35 + "\n"
            for param, value in self.ga.best_individual.items():
                params_text += f"{param:20s}: {value}\n"
            params_text += "-" * 35 + "\n"
            params_text += f"CV Accuracy: {self.ga.best_fitness:.4f}"

            self.best_params_text.delete('1.0', tk.END)
            self.best_params_text.insert('1.0', params_text)

    def start_ga(self):
        """Start the genetic algorithm"""
        try:
            pop_size = int(self.pop_size_var.get())
            crossover_rate = float(self.crossover_var.get())
            mutation_rate = float(self.mutation_var.get())
            max_gen = int(self.max_gen_var.get())

            # Initialize GA
            self.ga = RFHyperparameterGA(
                self.X_train, self.X_test, self.y_train, self.y_test,
                pop_size, crossover_rate, mutation_rate
            )
            self.ga.initialize_population()

            self.running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)

            self.log(f"\n{'='*50}")
            self.log(f"Starting GA Optimization:")
            self.log(f"  Population Size: {pop_size}")
            self.log(f"  Crossover Rate: {crossover_rate}")
            self.log(f"  Mutation Rate: {mutation_rate}")
            self.log(f"  Max Generations: {max_gen}")
            self.log(f"{'='*50}\n")

            # Run GA in separate thread
            thread = threading.Thread(target=self.run_ga, args=(max_gen,))
            thread.daemon = True
            thread.start()

        except ValueError as e:
            self.log(f"Error: Invalid parameter value! {str(e)}")

    def run_ga(self, max_generations):
        """Run the genetic algorithm"""
        for gen in range(max_generations):
            if not self.running:
                break

            best_ind, best_fit, avg_fit = self.ga.evolve()

            # Update UI
            self.root.after(0, self.update_ui, best_ind, best_fit, avg_fit)

            # Log every 5 generations
            if gen % 5 == 0 or gen == max_generations - 1:
                msg = f"Gen {gen+1}: Best Fitness={best_fit:.4f} | Avg={avg_fit:.4f}"
                self.root.after(0, self.log, msg)

        # Final evaluation
        if self.running and self.ga.best_individual:
            msgs = [
                f"\n{'='*50}",
                "GA Optimization Completed!",
                f"Total Generations: {self.ga.generation}",
                f"Best CV Accuracy: {self.ga.best_fitness:.4f}",
                f"{'='*50}\n"
            ]
            for msg in msgs:
                self.root.after(0, self.log, msg)

            # Evaluate on test set
            self.root.after(0, self.evaluate_ga_model)

        self.running = False
        self.root.after(0, self.finish_run)

    def update_ui(self, best_ind, best_fit, avg_fit):
        """Update UI elements - must be called from main thread"""
        try:
            if self.gen_label.winfo_exists():
                self.gen_label.config(text=str(self.ga.generation))
            if self.best_fitness_label.winfo_exists():
                self.best_fitness_label.config(text=f"{best_fit:.4f}")
            if self.avg_fitness_label.winfo_exists():
                self.avg_fitness_label.config(text=f"{avg_fit:.4f}")
            self.update_best_params_display()
            self.update_plot()
        except:
            pass  # Widget was destroyed

    def finish_run(self):
        """Finish the GA run"""
        try:
            if self.start_button.winfo_exists():
                self.start_button.config(state=tk.NORMAL)
            if self.stop_button.winfo_exists():
                self.stop_button.config(state=tk.DISABLED)
        except:
            pass

    def stop_ga(self):
        """Stop the genetic algorithm"""
        self.running = False
        self.log("\nGA stopped by user.\n")

    def evaluate_ga_model(self):
        """Evaluate GA-optimized model on test set"""
        if not self.ga or not self.ga.best_individual:
            return

        self.log("\nEvaluating GA-optimized model on test set...")

        rf = RandomForestClassifier(
            n_estimators=self.ga.best_individual['n_estimators'],
            max_depth=self.ga.best_individual['max_depth'],
            min_samples_split=self.ga.best_individual['min_samples_split'],
            min_samples_leaf=self.ga.best_individual['min_samples_leaf'],
            random_state=42,
            n_jobs=-1
        )

        rf.fit(self.X_train, self.y_train)
        y_pred = rf.predict(self.X_test)

        self.ga_results = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred, average='weighted'),
            'recall': recall_score(self.y_test, y_pred, average='weighted'),
            'f1': f1_score(self.y_test, y_pred, average='weighted'),
            'cm': confusion_matrix(self.y_test, y_pred),
            'params': self.ga.best_individual.copy()
        }

        self.log(f"GA Test Accuracy: {self.ga_results['accuracy']:.4f}")
        self.log(f"GA Test Precision: {self.ga_results['precision']:.4f}")
        self.log(f"GA Test Recall: {self.ga_results['recall']:.4f}")
        self.log(f"GA Test F1-Score: {self.ga_results['f1']:.4f}\n")

        self.update_results_comparison()

    def run_original(self):
        """Run RF with default parameters"""
        self.log("\nRunning Random Forest with Original (Default) Parameters...")

        rf = RandomForestClassifier(random_state=42, n_jobs=-1)
        rf.fit(self.X_train, self.y_train)
        y_pred = rf.predict(self.X_test)

        self.original_results = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred, average='weighted'),
            'recall': recall_score(self.y_test, y_pred, average='weighted'),
            'f1': f1_score(self.y_test, y_pred, average='weighted'),
            'cm': confusion_matrix(self.y_test, y_pred),
            'params': rf.get_params()
        }

        self.log(f"Original Test Accuracy: {self.original_results['accuracy']:.4f}")
        self.log(f"Original Test Precision: {self.original_results['precision']:.4f}")
        self.log(f"Original Test Recall: {self.original_results['recall']:.4f}")
        self.log(f"Original Test F1-Score: {self.original_results['f1']:.4f}\n")

        self.update_results_comparison()

    def run_grid_search(self):
        """Run Grid Search for hyperparameter optimization"""
        self.log("\nRunning Grid Search (this may take a while)...")

        param_grid = {
            'n_estimators': [50, 100, 150],
            'max_depth': [10, 20, 30],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }

        def grid_search_thread():
            rf = RandomForestClassifier(random_state=42, n_jobs=-1)
            grid = GridSearchCV(rf, param_grid, cv=3, scoring='accuracy', n_jobs=-1, verbose=0)
            grid.fit(self.X_train, self.y_train)

            y_pred = grid.predict(self.X_test)

            self.grid_results = {
                'accuracy': accuracy_score(self.y_test, y_pred),
                'precision': precision_score(self.y_test, y_pred, average='weighted'),
                'recall': recall_score(self.y_test, y_pred, average='weighted'),
                'f1': f1_score(self.y_test, y_pred, average='weighted'),
                'cm': confusion_matrix(self.y_test, y_pred),
                'params': grid.best_params_
            }

            self.root.after(0, self.grid_search_complete)

        thread = threading.Thread(target=grid_search_thread)
        thread.daemon = True
        thread.start()

    def grid_search_complete(self):
        """Called when grid search completes"""
        self.log(f"Grid Search Test Accuracy: {self.grid_results['accuracy']:.4f}")
        self.log(f"Grid Search Test Precision: {self.grid_results['precision']:.4f}")
        self.log(f"Grid Search Test Recall: {self.grid_results['recall']:.4f}")
        self.log(f"Grid Search Test F1-Score: {self.grid_results['f1']:.4f}")
        self.log(f"Best Parameters: {self.grid_results['params']}\n")

        self.update_results_comparison()

    def update_results_comparison(self):
        """Update the results comparison tab"""
        # Clear existing items
        for item in self.metrics_tree.get_children():
            self.metrics_tree.delete(item)

        # Add results
        if self.original_results:
            self.metrics_tree.insert('', tk.END, values=(
                'Original',
                f"{self.original_results['accuracy']:.4f}",
                f"{self.original_results['precision']:.4f}",
                f"{self.original_results['recall']:.4f}",
                f"{self.original_results['f1']:.4f}"
            ))

        if self.grid_results:
            self.metrics_tree.insert('', tk.END, values=(
                'Grid Search',
                f"{self.grid_results['accuracy']:.4f}",
                f"{self.grid_results['precision']:.4f}",
                f"{self.grid_results['recall']:.4f}",
                f"{self.grid_results['f1']:.4f}"
            ))

        if self.ga_results:
            self.metrics_tree.insert('', tk.END, values=(
                'GA Optimized',
                f"{self.ga_results['accuracy']:.4f}",
                f"{self.ga_results['precision']:.4f}",
                f"{self.ga_results['recall']:.4f}",
                f"{self.ga_results['f1']:.4f}"
            ))

        # Update confusion matrices
        self.plot_confusion_matrices()

    def plot_confusion_matrices(self):
        """Plot confusion matrices for all three methods"""
        for ax in self.axes_cm:
            ax.clear()

        results = [
            (self.original_results, 'Original', 0),
            (self.grid_results, 'Grid Search', 1),
            (self.ga_results, 'GA Optimized', 2)
        ]

        for result, title, idx in results:
            if result:
                sns.heatmap(result['cm'], annot=True, fmt='d', cmap='Blues',
                           ax=self.axes_cm[idx], cbar=True, square=True)
                self.axes_cm[idx].set_title(f'{title}\nAccuracy: {result["accuracy"]:.4f}',
                                           fontsize=10, fontweight='bold')
                self.axes_cm[idx].set_xlabel('Predicted Label')
                self.axes_cm[idx].set_ylabel('True Label')
            else:
                self.axes_cm[idx].text(0.5, 0.5, f'{title}\nNot yet run',
                                      ha='center', va='center', fontsize=12)
                self.axes_cm[idx].set_xticks([])
                self.axes_cm[idx].set_yticks([])

        self.fig_cm.tight_layout()
        self.canvas_cm.draw()


def main():
    root = tk.Tk()
    app = GAGui(root)
    root.mainloop()


if __name__ == "__main__":
    main()
