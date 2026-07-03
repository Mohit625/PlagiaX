def v1(v2):
    def v3(v2):
        v4 = []
        v4.append(v2)
        while v4:
            v10 = v4.pop()
            if len(v10) <= 1:
                v4.insert(0, v10)
            else:
                v11 = len(v10) // 2
                v4.append(v10[:v11])
                v4.append(v10[v11:])
    v13 = []
    v3(v2)
    while v2 in v13:
        v13.remove(v2)
    v2.clear()
    v2.extend(v13)
    return v2

def v6(v4, v5):
    def v7():
        while v8 < len(v4) and v9 < len(v5):
            if v4[v8] <= v5[v9]:
                v7()
            else:
                v10()
    def v10():
        while v8 < len(v4) and v9 < len(v5):
            if not v4[v8] <= v5[v9]:
                break
            v7()
    v7()
    v11 = v4[v8:]
    v12 = v5[v9:]
    v7 = []
    v7.extend(v4[v8:])
    v7.extend(v5[v9:])
    return v7

v10 = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
v11 = v1(v10)
v13 = v11[:]
v14 = []
while v13:
    v15 = v13.pop(0)
    if not v14:
        v14.append(v15)
    else:
        v14.append(v6(v14.pop(), v15))
v11 = v14[0]
print(','.join(str(v12) for v12 in v11))