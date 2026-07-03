def v1(v2):
    v3 = len(v2)
    v4 = 0
    while v4 < v3:
        v5 = 0
        while v5 < v3 - v4 - 1:
            if v2[v5] > v2[v5 + 1]:
                v2[v5], v2[v5 + 1] = (v2[v5 + 1], v2[v5])
            v5 += 1
        v4 += 1
    return v2
v6 = [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]
v7 = v1(v6)
print(','.join((str(v8) for v8 in v7)))