from collections import defaultdict, deque

def initialize_distance(n):
    return [-1] * n

def process_node(graph, dist, node):
    for neighbor in graph[node]:
        if dist[neighbor] == -1:
            dist[neighbor] = dist[node] + 1

def bfs_iterative(graph, start, n):
    dist = initialize_distance(n)
    dist[start] = 0
    queue = deque([start])
    while queue:
        node = queue.popleft()
        process_node(graph, dist, node)
        for neighbor in graph[node]:
            if dist[neighbor] != -1 and dist[neighbor] == dist[node] + 1:
                continue
            if dist[neighbor] == -1:
                dist[neighbor] = dist[node] + 1
                queue.append(neighbor)
    return dist

def compute_sum(dist):
    return sum(dist)

def main():
    n = 7
    graph = defaultdict(list)
    graph[0].extend([1, 2])
    graph[1].extend([0, 3])
    graph[2].extend([0, 3])
    graph[3].extend([1, 2, 4])
    graph[4].extend([3, 5])
    graph[5].extend([4, 6])
    graph[6].extend([5])
    dist = bfs_iterative(graph, 0, n)
    print(compute_sum(dist))

if __name__ == "__main__":
    main()