def v1(v2, v3):
    v4, v5 = (0, len(v2) - 1)
    while v4 <= v5:
        v6 = (v4 + v5) // 2
        if v2[v6] == v3:
            return v6
        elif v2[v6] < v3:
            v4 = v6 + 1
        else:
            v5 = v6 - 1
    return -1
v2 = list(range(0, 200, 2))
v7 = 0
for v3 in [4, 50, 198, 7, 101]:
    if v1(v2, v3) != -1:
        v7 += 1
print(v7)