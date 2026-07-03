import collections


def _process_queue_item(queue, graph, dist):
    node = queue.popleft()
    _visit_neighbors(node, graph, dist, queue)


def _visit_neighbors(node, graph, dist, queue):
    for neighbor in graph[node]:
        if dist[neighbor] == -1:
            dist[neighbor] = dist[node] + 1
            queue.append(neighbor)


def compute_distances(graph, start, n):
    dist = [-1] * n
    dist[start] = 0
    queue = collections.deque([start])

    while queue:
        _process_queue_item(queue, graph, dist)

    return dist


def run():
    n = 7
    graph = {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]}
    dist = compute_distances(graph, 0, n)
    print(sum(dist))


run()