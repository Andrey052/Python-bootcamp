x = int(input())

# отрицательные не считаем
if x < 0:
    print(False)
else:
    original = x  # сохраняем число
    rev = 0       # перевёрнутое число

    # переворачиваем число
    while x > 0:
        digit = x % 10       # последняя цифра
        rev = rev * 10 + digit
        x = x // 10          # убираем цифру

    # сравниваем
    print(original == rev)