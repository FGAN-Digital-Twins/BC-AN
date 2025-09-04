# GA.py
import random
import numpy as np
import matplotlib.pyplot as plt
from deap import base, creator, tools
import os


class GA:
    def __init__(self, module_types, l_mod=3, pop_size=50, max_generations=10):
        # Initialize the Genetic Algorithm for controller evolution.
        # Args:
        #     module_types (list): List of available module types
        #     l_mod (int): Number of modules per controller
        #     pop_size (int): Size of the population
        #     max_generations (int): Maximum number of generations to evolve[Stopping criteria]

        # Create output directory for storing graphs
        os.makedirs("/output", exist_ok=True)

        # Set param
        self.module_types = module_types
        self.l_mod = l_mod
        self.pop_size = pop_size
        self.max_generations = max_generations

        # Initialize DEAP framework
        self._setup_deap()

        # Initialize population and statistics
        self.population = self.toolbox.population(self.pop_size)
        self.stats = tools.Statistics(key=lambda ind: ind.fitness.values)
        self.stats.register("avg", np.mean)
        self.stats.register("std", np.std)
        self.stats.register("min", np.min)
        self.stats.register("max", np.max)

        self.logbook = tools.Logbook()
        self.logbook.header = ["gen", "evals", "min", "avg", "max"]
        self.hof = tools.HallOfFame(5)

        self.current_generation_data = []
        self.current_generation = 1

    def _setup_deap(self):
        # Set up the DEAP framework with fitness, individual, and toolbox configuration.

        # Create fitness and individual classes
        creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
        creator.create("Individual", list, fitness=creator.FitnessMin)

        # Initialize toolbox
        self.toolbox = base.Toolbox()
        self.toolbox.register("individual", tools.initIterate, creator.Individual, self._init_individual)
        self.toolbox.register("population", tools.initRepeat, list, self.toolbox.individual)

        # Register genetic operations
        self.toolbox.register("mate", tools.cxTwoPoint)
        self.toolbox.register("mutate", self._mutate)
        self.toolbox.register("select", tools.selTournament, tournsize=3)

    def _init_individual(self):
        # Initialize an individual (controller) with random modules and parameters.
        individual = []
        for _ in range(self.l_mod):
            mod_type = random.choice(self.module_types)

            # Set parameter based on module type
            if mod_type == 'pow':
                # rnd = random.uniform(0.5, 4)  # pow parameter range: 0.5-4
                # param = round(rnd, 2)
                param = random.randint(1, 10)
            else:
                # rnd = random.uniform(0.1, 10)  # Other modules parameter range: 0.1-10
                # param = round(rnd, 2)
                param = random.randint(1, 10)

            individual.append((mod_type, param))

        return individual

    def _mutate(self, ind):
        idx = random.randrange(self.l_mod)
        mod_type, param = ind[idx]

        if random.random() < 0.5:
            # Change module type
            new_mod = random.choice(self.module_types)
            if mod_type == 'pow':
                # rnd = random.uniform(0.5, 4)  # pow parameter range: 0.5-4
                # new_param = round(rnd, 2)
                new_param = random.randint(1, 10)
            else:
                # rnd = random.uniform(0.1, 10)  # Other modules parameter range: 0.1-10
                # new_param = round(rnd, 2)
                new_param = random.randint(1, 10)
            ind[idx] = (new_mod, new_param)

        return (ind,)

    def evolve_new_generation(self, generation_data):
        # Evolve a new generation from the current population.
        # Args:
        #     generation_data (list): Fitness data for the current generation
        # Returns:
        #     list: New population of individuals

        # Set fitness values for each individual
        for item in generation_data:
            ind = item['individual']
            ind.fitness.values = (item['fitness'],)

        # Record statistics
        self.hof.update(self.population)
        record = self.stats.compile(self.population)
        self.logbook.record(gen=self.current_generation, evals=len(generation_data), **record)
        print(self.logbook.stream)

        # Selection (Elite + New offspring from mutation and crossover)
        elites = tools.selBest([d['individual'] for d in generation_data], k=5)
        offspring = self.toolbox.select([d['individual'] for d in generation_data], len(self.population))
        offspring = list(map(self.toolbox.clone, offspring))

        # Crossover probability = 0.7
        for i in range(0, len(offspring) - 1, 2):
            if random.random() < 0.7:
                self.toolbox.mate(offspring[i], offspring[i + 1])
                del offspring[i].fitness.values
                del offspring[i + 1].fitness.values

        # Mutation probability = 0.4
        for mutant in offspring:
            if random.random() < 0.4:
                self.toolbox.mutate(mutant)
                del mutant.fitness.values

        # Replace the worst 5 individuals with elites
        combined = offspring
        worst_idx = sorted(range(len(combined)),
                           key=lambda i: (
                               combined[i].fitness.values if combined[i].fitness.valid else (float('inf'),)))[
                    -len(elites):]
        for idx, elite in zip(worst_idx, elites):
            combined[idx] = self.toolbox.clone(elite)

        # Update population and generation counter
        self.population = combined
        self.current_generation += 1
        self.current_generation_data = []

        return self.population

    def get_population_as_json(self, individual_to_json_func):
        # Convert the population to JSON format using the provided conversion function.
        # Args:
        #     individual_to_json_func (function): Function to convert individual to JSON
        # Returns:
        #     list: List of JSON representations of individuals

        return [individual_to_json_func(ind) for ind in self.population]

    def is_max_generations_reached(self):
        # Check if the maximum number of generations has been reached.
        return self.current_generation >= self.max_generations

    def get_current_generation(self):
        # Get the current generation number.
        return self.current_generation