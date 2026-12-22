import random
import string
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading


class GeneticAlgorithm:
    def __init__(self, target_string, population_size, crossover_rate, mutation_rate, fitness_type='ascii'):
        self.target_string = target_string
        self.population_size = population_size
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.fitness_type = fitness_type
        self.target_length = len(target_string)

        # Character set: uppercase, lowercase, space, and common punctuation
        self.charset = string.ascii_letters + string.digits + string.punctuation + ' '

        self.population = []
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.generation = 0
        self.best_individual = None
        self.is_running = False

    def initialize_population(self):
        """Create initial random population"""
        self.population = []
        for _ in range(self.population_size):
            chromosome = ''.join(random.choice(self.charset) for _ in range(self.target_length))
            self.population.append(chromosome)

    def calculate_fitness(self, chromosome):
        """Calculate fitness based on selected method"""
        if self.fitness_type == 'match':
            # Count matching characters at correct positions
            return sum(1 for i in range(self.target_length) if chromosome[i] == self.target_string[i])
        else:  # ascii difference
            # Calculate inverse of total ASCII difference (lower difference = higher fitness)
            total_diff = sum(abs(ord(chromosome[i]) - ord(self.target_string[i]))
                           for i in range(self.target_length))
            # Use inverse so higher fitness is better
            return 1000 / (1 + total_diff)

    def selection(self):
        """Tournament selection"""
        tournament_size = 3
        selected = []

        for _ in range(self.population_size):
            tournament = random.sample(self.population, tournament_size)
            winner = max(tournament, key=self.calculate_fitness)
            selected.append(winner)

        return selected

    def crossover(self, parent1, parent2):
        """Single-point crossover"""
        if random.random() < self.crossover_rate:
            crossover_point = random.randint(1, self.target_length - 1)
            child1 = parent1[:crossover_point] + parent2[crossover_point:]
            child2 = parent2[:crossover_point] + parent1[crossover_point:]
            return child1, child2
        else:
            return parent1, parent2

    def mutate(self, chromosome):
        """Random character mutation"""
        chromosome_list = list(chromosome)
        for i in range(len(chromosome_list)):
            if random.random() < self.mutation_rate:
                chromosome_list[i] = random.choice(self.charset)
        return ''.join(chromosome_list)

    def evolve(self):
        """Run one generation of evolution"""
        # Calculate fitness for all individuals
        fitness_scores = [self.calculate_fitness(ind) for ind in self.population]

        # Track statistics
        best_fitness = max(fitness_scores)
        avg_fitness = sum(fitness_scores) / len(fitness_scores)
        best_idx = fitness_scores.index(best_fitness)
        self.best_individual = self.population[best_idx]

        self.best_fitness_history.append(best_fitness)
        self.avg_fitness_history.append(avg_fitness)

        # Selection
        selected = self.selection()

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

    def is_solution_found(self):
        """Check if solution is found"""
        return self.best_individual == self.target_string


class GAGui:
    def __init__(self, root):
        self.root = root
        self.root.title("Genetic Algorithm - String Evolution")
        self.root.geometry("1200x800")

        self.ga = None
        self.running = False

        self.setup_ui()

    def setup_ui(self):
        # Left panel - Controls
        left_frame = ttk.Frame(self.root, padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Target string
        ttk.Label(left_frame, text="Target String:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.target_entry = ttk.Entry(left_frame, width=30)
        self.target_entry.insert(0, "HELLO WORLD")
        self.target_entry.grid(row=0, column=1, pady=5)

        # Population size
        ttk.Label(left_frame, text="Population Size:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.pop_size_var = tk.StringVar(value="200")
        ttk.Entry(left_frame, textvariable=self.pop_size_var, width=30).grid(row=1, column=1, pady=5)

        # Crossover rate
        ttk.Label(left_frame, text="Crossover Rate:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.crossover_var = tk.StringVar(value="0.8")
        ttk.Entry(left_frame, textvariable=self.crossover_var, width=30).grid(row=2, column=1, pady=5)

        # Mutation rate
        ttk.Label(left_frame, text="Mutation Rate:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.mutation_var = tk.StringVar(value="0.01")
        ttk.Entry(left_frame, textvariable=self.mutation_var, width=30).grid(row=3, column=1, pady=5)

        # Fitness type
        ttk.Label(left_frame, text="Fitness Type:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.fitness_type_var = tk.StringVar(value="ascii")
        fitness_combo = ttk.Combobox(left_frame, textvariable=self.fitness_type_var,
                                     values=["ascii", "match"], width=27, state="readonly")
        fitness_combo.grid(row=4, column=1, pady=5)

        # Max generations
        ttk.Label(left_frame, text="Max Generations:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.max_gen_var = tk.StringVar(value="1000")
        ttk.Entry(left_frame, textvariable=self.max_gen_var, width=30).grid(row=5, column=1, pady=5)

        # Buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)

        self.start_button = ttk.Button(button_frame, text="Start", command=self.start_ga)
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_ga, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=1, padx=5)

        # Status display
        status_frame = ttk.LabelFrame(left_frame, text="Status", padding="10")
        status_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        ttk.Label(status_frame, text="Generation:").grid(row=0, column=0, sticky=tk.W)
        self.gen_label = ttk.Label(status_frame, text="0", font=('Arial', 10, 'bold'))
        self.gen_label.grid(row=0, column=1, sticky=tk.W, padx=5)

        ttk.Label(status_frame, text="Best Fitness:").grid(row=1, column=0, sticky=tk.W)
        self.best_fitness_label = ttk.Label(status_frame, text="0", font=('Arial', 10, 'bold'))
        self.best_fitness_label.grid(row=1, column=1, sticky=tk.W, padx=5)

        ttk.Label(status_frame, text="Avg Fitness:").grid(row=2, column=0, sticky=tk.W)
        self.avg_fitness_label = ttk.Label(status_frame, text="0", font=('Arial', 10, 'bold'))
        self.avg_fitness_label.grid(row=2, column=1, sticky=tk.W, padx=5)

        ttk.Label(status_frame, text="Best String:").grid(row=3, column=0, sticky=tk.W)
        self.best_string_label = ttk.Label(status_frame, text="", font=('Courier', 10, 'bold'))
        self.best_string_label.grid(row=3, column=1, sticky=tk.W, padx=5)

        # Log
        log_frame = ttk.LabelFrame(left_frame, text="Log", padding="10")
        log_frame.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        self.log_text = scrolledtext.ScrolledText(log_frame, width=40, height=15)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Right panel - Plot
        right_frame = ttk.Frame(self.root, padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Configure grid weights
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        left_frame.rowconfigure(8, weight=1)
        log_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)

    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)

    def update_plot(self):
        """Update the fitness plot"""
        self.ax.clear()

        if self.ga and len(self.ga.best_fitness_history) > 0:
            generations = range(1, len(self.ga.best_fitness_history) + 1)
            self.ax.plot(generations, self.ga.best_fitness_history, 'b-', label='Best Fitness', linewidth=2)
            self.ax.plot(generations, self.ga.avg_fitness_history, 'r--', label='Average Fitness', linewidth=2)
            self.ax.set_xlabel('Generation', fontsize=12)
            self.ax.set_ylabel('Fitness', fontsize=12)
            self.ax.set_title('Genetic Algorithm - Fitness Evolution', fontsize=14, fontweight='bold')
            self.ax.legend()
            self.ax.grid(True, alpha=0.3)

        self.canvas.draw()

    def start_ga(self):
        """Start the genetic algorithm"""
        try:
            target = self.target_entry.get()
            pop_size = int(self.pop_size_var.get())
            crossover_rate = float(self.crossover_var.get())
            mutation_rate = float(self.mutation_var.get())
            fitness_type = self.fitness_type_var.get()
            max_gen = int(self.max_gen_var.get())

            if not target:
                self.log("Error: Target string cannot be empty!")
                return

            # Initialize GA
            self.ga = GeneticAlgorithm(target, pop_size, crossover_rate, mutation_rate, fitness_type)
            self.ga.initialize_population()

            self.running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)

            self.log(f"\n{'='*50}")
            self.log(f"Starting GA with parameters:")
            self.log(f"  Target: '{target}'")
            self.log(f"  Population: {pop_size}")
            self.log(f"  Crossover Rate: {crossover_rate}")
            self.log(f"  Mutation Rate: {mutation_rate}")
            self.log(f"  Fitness Type: {fitness_type}")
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

            # Update UI every generation (or every N generations for speed)
            if gen % 1 == 0:
                self.root.after(0, self.update_ui, best_ind, best_fit, avg_fit)

            # Log every 10 generations
            if gen % 10 == 0:
                self.log(f"Gen {gen+1}: Best='{best_ind}' | Fitness={best_fit:.2f}")

            # Check if solution found
            if self.ga.is_solution_found():
                self.log(f"\n{'='*50}")
                self.log(f"SOLUTION FOUND at Generation {gen+1}!")
                self.log(f"Final String: '{best_ind}'")
                self.log(f"Final Fitness: {best_fit:.2f}")
                self.log(f"{'='*50}\n")
                self.running = False
                self.root.after(0, self.finish_run)
                break

        if self.running:
            self.log(f"\n{'='*50}")
            self.log(f"Reached maximum generations ({max_generations})")
            self.log(f"Best String: '{self.ga.best_individual}'")
            self.log(f"Best Fitness: {self.ga.best_fitness_history[-1]:.2f}")
            self.log(f"{'='*50}\n")
            self.running = False
            self.root.after(0, self.finish_run)

    def update_ui(self, best_ind, best_fit, avg_fit):
        """Update UI elements"""
        self.gen_label.config(text=str(self.ga.generation))
        self.best_fitness_label.config(text=f"{best_fit:.2f}")
        self.avg_fitness_label.config(text=f"{avg_fit:.2f}")
        self.best_string_label.config(text=best_ind)
        self.update_plot()

    def finish_run(self):
        """Finish the GA run"""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def stop_ga(self):
        """Stop the genetic algorithm"""
        self.running = False
        self.log("\nGA stopped by user.\n")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)


def main():
    root = tk.Tk()
    app = GAGui(root)
    root.mainloop()


if __name__ == "__main__":
    main()
