def v1(v2):
    if len(v2) <= 1:
        return v2
    v3 = len(v2) // 2
    v4 = v1(v2[:v3])
    v5 = v1(v2[v3:])
    return v6(v4, v5)

def v6(v4, v5):
    v7 = []
    v8 = v9 = 0
    while v8 < len(v4) and v9 < len(v5):
        if v4[v8] <= v5[v9]:
            v7.append(v4[v8])
            v8 += 1
        else:
            v7.append(v5[v9])
            v9 += 1
    v7.extend(v4[v8:])
    v7.extend(v5[v9:])
    return v7
v10 = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
v11 = v1(v10)
print(','.join((str(v12) for v12 in v11)))