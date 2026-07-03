v1 = {}

def v2(v3):
    if v3 in v1:
        return v1[v3]
    if v3 <= 1:
        return v3
    v4 = v2(v3 - 1) + v2(v3 - 2)
    v1[v3] = v4
    return v4
v5 = 0
v6 = 0
while v6 < 20:
    v5 += v2(v6)
    v6 += 1
print(v5)