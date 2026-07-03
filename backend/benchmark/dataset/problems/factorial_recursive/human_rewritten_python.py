def v1(v2):
    if v2 <= 1:
        return 1
    return v2 * v1(v2 - 1)
v3 = 0
v4 = 1
while v4 < 11:
    v3 += v1(v4)
    v4 += 1
print(v3)