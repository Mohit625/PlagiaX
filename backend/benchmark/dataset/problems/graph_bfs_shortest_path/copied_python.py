# copy

from collections import deque





def bfs(graph, start, n):

    dist = [-1] * n

    dist[start] = 0

    queue = deque([start])

    while queue:

        node = queue.popleft()

        for neighbor in graph[node]:

            if dist[neighbor] == -1:

                dist[neighbor] = dist[node] + 1

                queue.append(neighbor)

    return dist





n = 7

graph = {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]}

dist = bfs(graph, 0, n)

print(sum(dist))
