s = input()

# проверка знака
sign = 1
if s[0] == '-':
    sign = -1
    s = s[1:]
elif s[0] == '+':
    s = s[1:]

# проверка на точку
parts = s.split('.')

if len(parts) > 2:
    print("Natural number was expected")
    exit()

# целая и дробная части
int_part = parts[0]
frac_part = parts[1] if len(parts) == 2 else "0"

# проверка, что это числа
if not int_part.isdigit() or not frac_part.isdigit():
    print("Natural number was expected")
    exit()

# перевод в число
num = int(int_part)

if frac_part != "":
    num += int(frac_part) / (10 ** len(frac_part))

num *= sign

# умножение и вывод
result = num * 2
print(f"{result:.3f}")