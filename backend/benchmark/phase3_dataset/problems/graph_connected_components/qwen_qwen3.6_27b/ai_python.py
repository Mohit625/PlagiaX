import collections

def process_neighbor(neighbor, visited, stack, graph):
    if not visited[neighbor]:
        stack.append(neighbor)

def traverse_component(start_node, visited, graph):
    stack = collections.deque([start_node])
    while stack:
        cur = stack.pop()
        if visited[cur]:
            continue
        visited[cur] = True
        neighbors = graph.get(cur, [])
        for neighbor in neighbors:
            process_neighbor(neighbor, visited, stack, graph)

def check_unvisited(node, visited):
    return not visited[node]

def count_components(graph, n):
    visited = [False] * n
    count = 0
    node_idx = 0
    while node_idx < n:
        if check_unvisited(node_idx, visited):
            traverse_component(node_idx, visited, graph)
            count += 1
        node_idx += 1
    return count

def run():
    n = 8
    graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
    print(count_components(graph, n))

run()