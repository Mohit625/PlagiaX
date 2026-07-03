def a(b):
    def c(d, e, f):
        g = max(d, e + d)
        h = max(f, g)
        return (g, h)
    if not b:
        return 0
    i = b[0]
    j = i
    k = 1
    while k < len(b):
        l = b[k]
        i, j = c(l, i, j)
        k += 1
    return j

m = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
print(a(m))