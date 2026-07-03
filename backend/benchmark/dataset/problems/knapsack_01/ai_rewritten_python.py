def initialize_table(n, capacity):
    table = []
    for _ in range(n + 1):
        row = [0] * (capacity + 1)
        table.append(row)
    return table

def handle_inner_loop(i, weight, value, capacity, table):
    for j in range(capacity + 1):
        table[i][j] = table[i-1][j]
        if not (weight > j):
            temp = table[i-1][j - weight] + value
            table[i][j] = max(table[i][j], temp)
    return table

def process_outer_loop(weights, values, capacity, table):
    n = len(weights)
    for i in range(1, n + 1):
        table = handle_inner_loop(i, weights[i-1], values[i-1], capacity, table)
    return table

def v1(v2, v3, v4):
    v5 = len(v2)
    v6 = initialize_table(v5, v4)
    v6 = process_outer_loop(v2, v3, v4, v6)
    return v6[v5][v4]

v2 = [2, 3, 4, 5, 9]
v3 = [3, 4, 5, 8, 10]
v4 = 20
print(v1(v2, v3, v4))