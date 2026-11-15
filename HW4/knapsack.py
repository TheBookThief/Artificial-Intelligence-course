from typing import List, Tuple
import copy
import math
import random
def generate_initial_population(n: int, m: int, population_size: int, items: List[Tuple[int,int]]):
    #use weight to roughly estimate amount of items 
    sum_weights = sum([x[0] for x in items])
    average_weight = sum_weights // n
    avg_number_of_items = m // average_weight
    probability = avg_number_of_items / n / 2
    
    population = []
    for i in range(population_size):
        population.append([])
        for _ in range(n):
            if random.random() <= probability:
                population[i].append(1)
            else:
                population[i].append(0)
    return population

def fitness(arr: List[int], n: int, items: List[Tuple[int,int]], m: int):
    weight = 0
    cost = 0
    for i in range(n):
        if arr[i] == 1:
            weight += items[i][0]
            cost += items[i][1]
    if weight > m:
        return m-weight
    return cost

def generate_parents(population_size: int, n: int, population: List[List[int]], population_fitness: List[int]):
    parents_indices = [] 
    def choose_between(idx1, idx2):
        if population_fitness[idx1] < population_fitness[idx2]:
            idx1, idx2 = idx2, idx1
        
        coinflip = random.random()
        #60 to 40 to choose the better one for a parent
        if coinflip <= 0.60:
            return idx1
        else:
            return idx2
    
    #must be a power of 2
    tournament_competitors = 2
    for _ in range(population_size):
        idxes = [random.randint(0, population_size-1) for _ in range(tournament_competitors)] 
        while len(idxes) > 1:
            idxes = [choose_between(idxes[i], idxes[i+1]) for i in range(0,len(idxes),2)]
        parents_indices.append(idxes[0])

    return parents_indices

def crossover_population(population_size: int, n: int, population: List[List[int]], population_parents: List[int]):
    #signle point crossover
    crossover_population = []
    for i in range(0, population_size, 2):
        p1_idx, p2_idx = population_parents[i], population_parents[i+1]
        crossover_prob = random.random()
        #60 to 40 to crossover
        if crossover_prob <= 0.6:
            crossover_idx = random.randint(1,n-1)            
            c1 = copy.deepcopy(population[p1_idx][:crossover_idx]) + copy.deepcopy(population[p2_idx][crossover_idx:])
            c2 = copy.deepcopy(population[p2_idx][:crossover_idx]) + copy.deepcopy(population[p1_idx][crossover_idx:])
            crossover_population.append(c1)
            crossover_population.append(c2)
        else:
            c1 = copy.deepcopy(population[p1_idx])
            c2 = copy.deepcopy(population[p2_idx])
            crossover_population.append(c1)
            crossover_population.append(c2)
    return crossover_population

def mutate_population(population_size: int, n: int, population: List[List[int]], m: int, items:List[Tuple[int,int]]):
    for i in range(population_size):
        for j in range(n):
            if random.random() < 2/n:
                population[i][j] = 1-population[i][j]
                # if population[i][j] == 1 and fitness(population, n, items, m) < 0:
                #     #revert if mutation makes it invalid
                #     population[i][j] = 1-population[i][j]
    return population

def find_best_in_population(population_size: int, population: List[List[int]], population_fitness: List[int]):
    maximum_fitness = max(population_fitness)
    for i in range(population_size):
        if population_fitness[i] == maximum_fitness:
            best_in_pop = copy.deepcopy(population[i])
            return best_in_pop

def solve(n: int, m: int, items: List[Tuple[int,int]]):
    POPULATION_SIZE = 200
    population = generate_initial_population(n, m, POPULATION_SIZE, items)
    population_best = 0
    population_best_count = 0
    iters = 0
    while population_best_count < 50000 and iters <= 5000000:
        population_fitness = [fitness(x, n, items, m) for x in population]
        best_in_population = find_best_in_population(POPULATION_SIZE, population, population_fitness)
        population_parents = generate_parents(POPULATION_SIZE, n, population, population_fitness)
        population_crossover = crossover_population(POPULATION_SIZE, n, population, population_parents)
        population_mutated = mutate_population(POPULATION_SIZE, n, population_crossover, m, items)
        population_mutated[0] = best_in_population
        population = population_mutated

        if max(population_fitness) == population_best:
            population_best_count += 1
        elif max(population_fitness) > population_best:
            population_best = max(population_fitness)
            population_best_count = 1
        # print(population_best)
        print(max(population_fitness))
        iters += 1
    print("")
    print(population_best)

if __name__ == '__main__':
    m, n = [int(x) for x in input().split(" ")]
    items = []
    for i in range(n):
        wi, ci = [int(x) for x in input().split(" ")]
        items.append((wi,ci))
    solve(n, m, items)




"""
5000 5
90 150
130 35
1530 200
500 160
150 60
"""