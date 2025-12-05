import math
import random
import time

# ======= SETTINGS =======
GRAPH_TYPE = "A"     # "A" = first graph, "B" = second graph
GRAPH_A_PATH = "TSP_1000_euclidianDistance.txt"
GRAPH_B_PATH = "TSP_1000_randomDistance.txt"
SID = "925630733"
TIME_LIMIT = 60
# ========================


# ========================
# Edge List Reader (FOR BOTH A & B)
# Format:
#   1000
#   Node1 Node2 Distance
#   1 2 26.98
#   1 3 53.74
# ========================

def read_edge_list_graph(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    n = int(lines[0].strip())   # number of nodes
    cost = [[0.0] * n for _ in range(n)]

    # Skip header (line 1), data starts at line 2
    for line in lines[2:]:
        parts = line.split()
        if len(parts) != 3:
            continue
        u = int(parts[0]) - 1
        v = int(parts[1]) - 1
        d = float(parts[2])
        cost[u][v] = d
        cost[v][u] = d

    ids = [str(i) for i in range(n)]
    return ids, cost


# ========================
# Cost function
# ========================

def make_matrix_cost(mat):
    return lambda i, j: mat[i][j]


# ========================
# TSP Utilities
# ========================

def tour_length(tour, costf):
    return sum(costf(tour[i], tour[i+1]) for i in range(len(tour)-1))


def nearest_neighbor(start, n, costf):
    unvisited = set(range(n))
    tour = [start]
    unvisited.remove(start)
    cur = start

    while unvisited:
        nxt = min(unvisited, key=lambda j: costf(cur, j))
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt

    tour.append(start)
    return tour


def two_opt(tour, costf, end_time):
    n = len(tour) - 1
    improved = True

    while improved and time.time() < end_time:
        improved = False
        for i in range(1, n - 2):
            if time.time() >= end_time:
                break
            for j in range(i + 1, n - 1):
                if j == i + 1:
                    continue

                a, b = tour[i - 1], tour[i]
                c, d = tour[j], tour[j + 1]

                old_cost = costf(a, b) + costf(c, d)
                new_cost = costf(a, c) + costf(b, d)

                if new_cost < old_cost:
                    tour[i:j+1] = reversed(tour[i:j+1])
                    improved = True
                    break
            if improved:
                break

    return tour


# ========================
# Solver
# ========================

def solve(costf, ids, t_lim):
    n = len(ids)
    start_time = time.time()
    end_time = start_time + t_lim

    best = None
    best_cost = float("inf")
    cycles = 0

    while time.time() < end_time:
        start = random.randrange(n)
        t = nearest_neighbor(start, n, costf)
        cycles += 1
        t = two_opt(t, costf, end_time)
        c = tour_length(t, costf)

        if c < best_cost:
            best_cost = c
            best = t

    return best, best_cost, cycles, time.time() - start_time


# ========================
# MAIN
# ========================

def main():
    print("Running TSP...")

    # Both Graph A & B use edge list format
    if GRAPH_TYPE == "A":
        ids, mat = read_edge_list_graph(GRAPH_A_PATH)
    else:
        ids, mat = read_edge_list_graph(GRAPH_B_PATH)

    costf = make_matrix_cost(mat)

    tour, best_cost, cycles, runtime = solve(costf, ids, TIME_LIMIT)

    print(f"Runtime: {runtime:.2f} s")
    print(f"Cycles evaluated: {cycles:.3e}")
    print(f"Best cost: {best_cost:.2f}")

    mapped = [ids[i] for i in tour]

    # correct file name
    outname = f"solution_{SID}_{GRAPH_TYPE}.txt"
    with open(outname, "w", encoding="utf-8") as f:
        f.write(", ".join(mapped))

    print(f"Solution saved as {outname}")


if __name__ == "__main__":
    main()
