def v1(v2, v3):
    v4 = [False] * v3

    def v5(v6):
        v7 = [v6]
        while v7:
            v8 = v7.pop()
            if v4[v8]:
                continue
            v4[v8] = True
            for v9 in v2[v8]:
                if not v4[v9]:
                    v7.append(v9)
    v10 = 0
    v6 = 0
    while v6 < v3:
        if not v4[v6]:
            v5(v6)
            v10 += 1
        v6 += 1
    return v10
v3 = 8
v2 = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
print(v1(v2, v3))