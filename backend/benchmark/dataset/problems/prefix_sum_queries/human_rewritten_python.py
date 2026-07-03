def v1(v2):
    v3 = [0] * (len(v2) + 1)
    v4 = 0
    while v4 < len(v2):
        v3[v4 + 1] = v3[v4] + v2[v4]
        v4 += 1
    return v3

def v5(v3, v6, v7):
    return v3[v7 + 1] - v3[v6]
v8 = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
v3 = v1(v8)
v9 = [(0, 3), (2, 6), (0, 9), (5, 5)]
v10 = 0
for v6, v7 in v9:
    v10 += v5(v3, v6, v7)
print(v10)