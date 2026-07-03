from queue import Queue, Empty

def _process_neighbor(neighbor, current, dist, q):
    if dist[neighbor] != -1:
        return
    dist[neighbor] = dist[current] + 1
    q.put(neighbor)

def _process_current(node, graph, dist, q):
    it = iter(graph[node])
    while True:
        try:
            neighbor = next(it)
        except StopIteration:
            break
        _process_neighbor(neighbor, node, dist, q)

def _node_stream(q):
    while True:
        try:
            node = q.get_nowait()
        except Empty:
            break
        yield node

def bfs(graph, start, n):
    dist = [-1] * n
    dist[start] = 0
    q = Queue()
    q.put(start)
    for node in _node_stream(q):
        _process_current(node, graph, dist, q)
    return dist

def _run():
    n = 7
    graph = {
        0: [1, 2],
        1: [0, 3],
        2: [0, 3],
        3: [1, 2, 4],
        4: [3, 5],
        5: [4, 6],
        6: [5],
    }
    distances = bfs(graph, 0, n)
    print(sum(distances))

if __name__ == "__main__":
    _run()