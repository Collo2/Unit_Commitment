import numpy as np
import gurobipy as gp
from gurobipy import GRB

#Custom Dataset
units = [
    {"name": "G1", "Pmin": 50, "Pmax": 200, "a": 0.004, "b": 5.3, "c": 500,
     "startup": 1000, "shutdown": 500, "min_up": 3, "min_down": 2,
     "initial_status": 1, "initial_time": 5},

    {"name": "G2", "Pmin": 30, "Pmax": 150, "a": 0.006, "b": 5.5, "c": 400,
     "startup": 800, "shutdown": 400, "min_up": 2, "min_down": 2,
     "initial_status": 1, "initial_time": 3},

    {"name": "G3", "Pmin": 20, "Pmax": 100, "a": 0.009, "b": 6.0, "c": 200,
     "startup": 600, "shutdown": 300, "min_up": 2, "min_down": 1,
     "initial_status": 0, "initial_time": 4}
]

T = 24

demand = [300,280,260,250,240,260,300,350,400,450,480,500,520,540,560,550,530,500,480,460,440,420,380,340]

#Initializing the Lagrange Multipliers
lambdas = np.zeros(T)

#DP(ON/OFF Decisions)
def solve_unit_dp(unit, lambdas):
    dp = [{} for _ in range(T)]
    parent = [{} for _ in range(T)]

    # initial state
    init = (unit["initial_status"], unit["initial_time"])
    dp[0][init] = 0

    #State Transitions
    for t in range(T):
        for (status, time_in_state), cost_so_far in dp[t].items():

            for new_status in [0, 1]:

                #MIN ON/OFF time
                if status == 1 and new_status == 0:
                    if time_in_state < unit["min_up"]:
                     continue

                if status == 0 and new_status == 1:
                    if time_in_state < unit["min_down"]:
                        continue

                #Cost Calculation
                if new_status == 1:
                    Pmid = (unit["Pmin"] + unit["Pmax"]) / 2
                    fuel = unit["a"] * Pmid ** 2 + unit["b"] * Pmid + unit["c"]
                    c = fuel - lambdas[t] * Pmid
                else:
                    c = 0

                #Startup/Shutdown Cost
                if status == 0 and new_status == 1:
                    c += unit["startup"]

                if status == 1 and new_status == 0:
                    c += unit["shutdown"]

                #Storing Optimal State
                new_time = time_in_state + 1 if new_status == status else 1
                new_state = (new_status, new_time)

                dp[t].setdefault(new_state, float("inf"))

                if cost_so_far + c < dp[t][new_state]:
                dp[t][new_state] = cost_so_far + c
                parent[t][new_state] = (status, time_in_state)

                #ON/OFF Schedula for One Unit
                last_state = min(dp[T-1], key=dp[T-1].get)
                u = [0]*T

                for t in reversed(range(T)):
                    u[t] = last_state[0]
                    last_state = parent[t].get(last_state, last_state)

                return u
