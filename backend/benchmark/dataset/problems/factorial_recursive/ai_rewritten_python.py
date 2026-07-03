def f(n):
    r = 1
    c = n
    while c > 1:
        r *= c
        c -= 1
    return r

def a(t, v):
    return t + f(v)

def s():
    t = 0
    for i in range(1, 11):
        t = a(t, i)
    return t

print(s())