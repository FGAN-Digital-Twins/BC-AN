# coding: utf-8
import json
import itertools



# Import the Controller and Module class definition and the list of modules
from Mod_Ctr import *
from GA import *
import matplotlib.pyplot as plt
import requests
from flask import Flask, jsonify, abort, make_response, request, url_for
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry


# In this proof of concept just use combinations of 3 modules
# MODULE_TYPES = ['mul', 'sum', 'sub', 'pow']
MODULE_TYPES = ['mul', 'sum', 'sub']

# Convert module tuple into module
def tup_to_mod(tup):
    mod, param = tup
    f = function_map[mod][0]
    rep = function_map[mod][1]
    return Module(f, mod, rep, param)


# Convert individual to controller JSON
def individual_to_controller_json(individual):
    param_list = []
    module_list = []
    for mod_type, param in individual:
        module = tup_to_mod((mod_type, param))
        module_list.append(module)
        param_list.append(param)
    controller = Controller(module_list, param_list)
    return json.dumps(controller.get_dict())

# Initialize the genetic algorithm
ga = GA(MODULE_TYPES, l_mod=5, pop_size=50, max_generations=10)

# Initialize controller list
controller_list = ga.get_population_as_json(individual_to_controller_json)
current_controller_index = 0

# Set a retry strategy in case the marketplace is not yet up
retry_strategy = Retry(total=10, backoff_factor=1)
adapter = HTTPAdapter(max_retries=retry_strategy)
http = requests.Session()
http.mount("https://", adapter)
http.mount("http://", adapter)

data = {'file': controller_list[0]}
print(data)

res = http.post('http://172.16.239.13:3000/upload', json=data)
returned_data = res.json()
print(returned_data)

# Flask API
app = Flask(__name__)




@app.route('/exp_rep', methods=["POST"])
def receive_exp_rep():
    global current_controller_index, controller_list

    # Receive the exp_rep from the market place
    rx = request.json
    results = rx['results']
    value = results['value']

    # Update generation data from report
    ind = ga.population[current_controller_index]
    controller_json = controller_list[current_controller_index]
    ga.current_generation_data.append({'individual': ind, 'json': controller_json, 'fitness': value})
    current_controller_index += 1

    # Early stopping condition
    if value < 1:
        print(f"Find suitable controller! Value={value}")
        visualize_progress(ga)
        save_logbook(ga)
        return rx, 200

    # Check if we need to evolve to next generation
    if current_controller_index < len(controller_list):
        # Send next controller
        data = {'file': controller_list[current_controller_index]}
        res = http.post('http://172.16.239.13:3000/upload', json=data)
        print(res.json())
    else:
        print(f"Generation {ga.current_generation} completed. Starting evolution")
        # Check if max generations reached
        if ga.is_max_generations_reached():
            print("Reached max generations.")
            visualize_progress(ga)
            save_logbook(ga)
            return rx, 200

        # Evolve to next generation
        ga.evolve_new_generation(ga.current_generation_data)
        controller_list = ga.get_population_as_json(individual_to_controller_json)
        current_controller_index = 0

        # Send first controller of new generation
        data = {'file': controller_list[current_controller_index]}
        res = http.post('http://172.16.239.13:3000/upload', json=data)
        print(res.json())

    return rx, 201

def visualize_progress(ga):
        # Visualize the evolution progress by plotting fitness values over generations.
        gen = ga.logbook.select("gen")
        fit_avg = ga.logbook.select("avg")
        fit_min = ga.logbook.select("min")

        plt.figure(figsize=(10, 6))
        plt.plot(gen, fit_avg, "g--", linewidth=2, markersize=8, label="Avg Fitness")

        for i, (g, value) in enumerate(zip(gen, fit_avg)):
            plt.annotate(f'{value:.4f}',
                         xy=(g, value),
                         textcoords='offset points',
                         ha='center',
                         fontsize=8,
                         alpha=0.7,
                         bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))

        y_min = min(min(fit_min), min(fit_avg)) * 0.99
        y_max = max(max(fit_min), max(fit_avg)) * 1.01
        plt.ylim(y_min, y_max)

        plt.xlabel("Generation")
        plt.ylabel("Fitness Value")
        plt.title("Evolution of Fitness over Generations")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig("/output/plot.png")
        plt.close()


def save_logbook(ga, filename="/output/logbook.json"):
    # Save logbook as JSON
    log_data = {
        "gen": ga.logbook.select("gen"),
        "min": ga.logbook.select("min"),
        "avg": ga.logbook.select("avg"),
        "max": ga.logbook.select("max"),
        "std": ga.logbook.select("std") if "std" in ga.logbook.chapters[""] else [],
    }

    with open(filename, 'w') as f:
        json.dump(log_data, f, indent=4)

    print(f"Logbook saved to {filename}")

if __name__ == "__main__":
    # Run the FLASK API
    app.run(debug=True, host='0.0.0.0', port='6004')