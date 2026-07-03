def factorial(x):
    if x <= 1:
        return 1
    return x * factorial(x - 1)


result = 0
for j in range(10):
    result += factorial(j)
print(result)
