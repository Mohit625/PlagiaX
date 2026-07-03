from collections import deque

def setup_data(graph, start, size):
    return [-1] * size, deque([start])

def process_node(graph, visited, queue):
    if not queue:
        return False
    current = queue.popleft()
    for neighbor in graph[current]:
        if visited[neighbor] == -1:
            visited[neighbor] = visited[current] + 1
            queue.append(neighbor)
    return True

def v1(v2, v3, v4):
    v5, v6 = setup_data(v2, v3, v4)
    v5[v3] = 0
    while process_node(v2, v5, v6):
        pass
    return v5

v4 = 7
v2 = {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]}
v5 = v1(v2, 0, v4)
print(sum(v5))