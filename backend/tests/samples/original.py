def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)


total = 0
for i in range(10):
    total += fact(i)
print(total)
