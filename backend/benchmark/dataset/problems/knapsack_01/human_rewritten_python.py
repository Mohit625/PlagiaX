def v1(v2, v3, v4):
    v5 = len(v2)
    v6 = [[0] * (v4 + 1) for v7 in range(v5 + 1)]
    v8 = 1
    while v8 < v5 + 1:
        v9 = 0
        while v9 < v4 + 1:
            v6[v8][v9] = v6[v8 - 1][v9]
            if v2[v8 - 1] <= v9:
                v10 = v6[v8 - 1][v9 - v2[v8 - 1]] + v3[v8 - 1]
                v6[v8][v9] = max(v6[v8][v9], v10)
            v9 += 1
        v8 += 1
    return v6[v5][v4]
v2 = [2, 3, 4, 5, 9]
v3 = [3, 4, 5, 8, 10]
v4 = 20
print(v1(v2, v3, v4))