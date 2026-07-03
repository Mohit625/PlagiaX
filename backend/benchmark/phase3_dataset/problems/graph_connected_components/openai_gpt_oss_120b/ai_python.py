import collections

def _process_neighbor(neighbor, visited, stack):
    if visited[neighbor]:
        return
    stack.append(neighbor)

def _process_stack_node(cur, visited, graph, stack):
    if visited[cur]:
        return
    visited[cur] = True
    neigh_iter = iter(graph[cur])
    while True:
        try:
            neighbor = next(neigh_iter)
        except StopIteration:
            break
        _process_neighbor(neighbor, visited, stack)

def dfs_iterative(start, graph, visited):
    stack = collections.deque([start])
    for cur in iter(lambda: stack.pop() if stack else None, None):
        _process_stack_node(cur, visited, graph, stack)

def _maybe_start_dfs(node, graph, visited):
    if visited[node]:
        return 0
    dfs_iterative(node, graph, visited)
    return 1

def count_components(graph, n):
    visited = [False] * n
    count = 0
    i = 0
    while i < n:
        node = i
        count += _maybe_start_dfs(node, graph, visited)
        i += 1
    return count

n = 8
graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
print(count_components(graph, n))