from collections import defaultdict, deque


def initialize_distance(n, start):
    dist = [float('inf')] * n
    dist[start] = 0
    return dist


def get_neighbors(graph, node):
    return graph[node]


def update_distance(dist, node, neighbor):
    if dist[neighbor] > dist[node] + 1:
        dist[neighbor] = dist[node] + 1
        return True
    return False


def bfs_iterative(graph, start, n):
    dist = initialize_distance(n, start)
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in get_neighbors(graph, node):
            if update_distance(dist, node, neighbor):
                queue.append(neighbor)
    return dist


def calculate_sum(dist):
    return sum(dist)


def main(graph, start, n):
    if not graph or n <= 0:
        return 0
    dist = bfs_iterative(graph, start, n)
    return calculate_sum(dist)


n = 7
graph = defaultdict(list, {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]})
print(main(graph, 0, n))