# copy

def count_components(graph, n):

    visited = [False] * n



    def dfs(node):

        stack = [node]

        while stack:

            cur = stack.pop()

            if visited[cur]:

                continue

            visited[cur] = True

            for neighbor in graph[cur]:

                if not visited[neighbor]:

                    stack.append(neighbor)



    count = 0

    for node in range(n):

        if not visited[node]:

            dfs(node)

            count += 1

    return count





n = 8

graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}

print(count_components(graph, n))
