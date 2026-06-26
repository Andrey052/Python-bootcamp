# читаем первый вектор
a = list(map(float, input().split()))

# читаем второй вектор
b = list(map(float, input().split()))

# перемножаем соответствующие элементы и суммируем
result = sum(list(map(lambda x, y: x * y, a, b)))

# вывод
print(result)