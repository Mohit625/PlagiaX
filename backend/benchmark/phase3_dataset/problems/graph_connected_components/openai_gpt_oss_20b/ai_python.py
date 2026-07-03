import collections

def _process_stack_item(cur, graph, visited, stack):
    if visited[cur]:
        return
    visited[cur] = True
    it = iter(graph[cur])
    while True:
        try:
            neighbor = next(it)
        except StopIteration:
            break
        if visited[neighbor]:
            continue
        stack.append(neighbor)

def _iterate_stack(stack, graph, visited):
    for cur in iter(lambda: stack.pop() if stack else None, None):
        _process_stack_item(cur, graph, visited, stack)

def _process_node(node, graph, visited, count_container):
    if visited[node]:
        return
    _iterate_stack(collections.deque([node]), graph, visited)
    count_container[0] += 1

def _iterate_nodes(n, graph, visited):
    idx = 0
    count_container = [0]
    while idx < n:
        node = idx
        idx += 1
        _process_node(node, graph, visited, count_container)
    return count_container[0]

def count_components(graph, n):
    visited = [False] * n
    return _iterate_nodes(n, graph, visited)

n = 8
graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
print(count_components(graph, n))