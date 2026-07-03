def a(b, c):
    d = [False] * c
    e = 0

    def f(g):
        h = [g]
        while h:
            i = h.pop()
            if d[i]:
                continue
            d[i] = True
            for j in b[i]:
                if not d[j]:
                    h.append(j)

    def k(l):
        nonlocal e
        f(l)
        e += 1

    m = 0
    while m < c:
        if not d[m]:
            k(m)
        m += 1
    return e


def n():
    o = 8
    p = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
    return a(p, o)


print(n())