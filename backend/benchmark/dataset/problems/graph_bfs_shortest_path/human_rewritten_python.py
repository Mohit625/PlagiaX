from collections import deque

def v1(v2, v3, v4):
    v5 = [-1] * v4
    v5[v3] = 0
    v6 = deque([v3])
    while v6:
        v7 = v6.popleft()
        for v8 in v2[v7]:
            if v5[v8] == -1:
                v5[v8] = v5[v7] + 1
                v6.append(v8)
    return v5
v4 = 7
v2 = {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]}
v5 = v1(v2, 0, v4)
print(sum(v5))