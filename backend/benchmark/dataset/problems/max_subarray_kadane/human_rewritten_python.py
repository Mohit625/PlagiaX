def v1(v2):
    v3 = v2[0]
    v4 = v2[0]
    for v5 in v2[1:]:
        v4 = max(v5, v4 + v5)
        v3 = max(v3, v4)
    return v3
v6 = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
print(v1(v6))