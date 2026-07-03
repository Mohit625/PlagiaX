import collections

def iterative_factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def process_neighbor(neighbor, node, dist, queue):
    if dist[neighbor] != -1:
        return
    dist[neighbor] = dist[node] + 1
    queue.append(neighbor)

def process_node(node, graph, dist, queue):
    neighbors = graph[node]
    i = 0
    while i < len(neighbors):
        neighbor = neighbors[i]
        i += 1
        process_neighbor(neighbor, node, dist, queue)

def bfs(graph, start, n):
    dist = [-1] * n
    dist[start] = 0
    queue = collections.deque([start])
    for node in iter(lambda: queue.popleft() if queue else None, None):
        process_node(node, graph, dist, queue)
    return dist

def main():
    n = 7
    graph = {
        0