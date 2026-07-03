from collections import deque, defaultdict

def initialize_visited(n):
    return [False] * n

def process_node(graph, node, visited, result):
    queue = deque([node])
    while queue:
        cur = queue.popleft()
        if visited[cur]:
            continue
        visited[cur] = True
        for neighbor in graph[cur]:
            if not visited[neighbor]:
                queue.append(neighbor)

def count_unvisited(graph, visited):
    count = 0
    for node in range(len(visited)):
        if not visited[node]:
            process_node(graph, node, visited, None)
            count += 1
    return count

def count_components(graph, n):
    visited = initialize_visited(n)
    return count_unvisited(graph, visited)

def main():
    n = 8
    graph = defaultdict(list)
    graph[0].extend([1])
    graph[1].extend([0, 2])
    graph[2].append(1)
    graph[3].append(4)
    graph[4].append(3)
    graph[5].extend([6, 7])
    graph[6].append(5)
    graph[7].append(5)
    print(count_components(graph, n))

if __name__ == "__main__":
    main()