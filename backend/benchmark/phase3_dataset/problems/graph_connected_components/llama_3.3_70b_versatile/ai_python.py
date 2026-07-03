from collections import deque

def initialize_visited(n):
    return [False] * n

def is_unvisited(visited, node):
    return not visited[node]

def mark_visited(visited, node):
    visited[node] = True

def get_unvisited_neighbors(graph, visited, node):
    return [neighbor for neighbor in graph[node] if is_unvisited(visited, neighbor)]

def traverse_node(graph, visited, node):
    stack = deque([node])
    while stack:
        cur = stack.pop()
        if is_unvisited(visited, cur):
            mark_visited(visited, cur)
            stack.extend(get_unvisited_neighbors(graph, visited, cur))

def count_unvisited_nodes(visited):
    return sum(1 for node in visited if not node)

def count_components(graph, n):
    visited = initialize_visited(n)
    for node in range(n):
        if is_unvisited(visited, node):
            traverse_node(graph, visited, node)
    return count_unvisited_nodes(visited)

n = 8
graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
print(count_components(graph, n))