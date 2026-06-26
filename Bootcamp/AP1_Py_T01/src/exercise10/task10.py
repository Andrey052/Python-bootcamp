try:
    # Читаем первую строку
    first_line = input().split()

    # Должно быть ровно 2 значения
    if len(first_line) != 2:
        print("Incorrect input")
        exit()

    # Преобразуем в числа
    n = int(first_line[0])           # количество аппаратов
    required_time = int(first_line[1])  # требуемое время

    # Проверка на натуральные числа
    if n <= 0 or required_time <= 0:
        print("Incorrect input")
        exit()

    # Словарь: год → список аппаратов
    # пример: {2023: [(cost, time), ...]}
    devices = {}

    # Читаем данные об аппаратах
    for _ in range(n):
        line = input().split()

        # В строке должно быть 3 числа
        if len(line) != 3:
            print("Incorrect input")
            exit()

        year = int(line[0])
        cost = int(line[1])
        time = int(line[2])

        # Проверка значений
        if year <= 0 or cost <= 0 or time <= 0:
            print("Incorrect input")
            exit()

        # Добавляем в словарь по году
        if year not in devices:
            devices[year] = []

        devices[year].append((cost, time))

    # минимальная стоимость
    min_cost = None

    # Перебираем каждый год отдельно
    for year in devices:
        group = devices[year]  # список аппаратов одного года

        # Перебираем все пары аппаратов
        for i in range(len(group)):
            for j in range(i + 1, len(group)):

                cost1, time1 = group[i]
                cost2, time2 = group[j]

                # Проверяем: хватает ли времени
                if time1 + time2 >= required_time:

                    total_cost = cost1 + cost2

                    # Обновляем минимальную стоимость
                    if min_cost is None or total_cost < min_cost:
                        min_cost = total_cost

    # Если подходящая пара не найдена
    if min_cost is None:
        print("Incorrect input")
    else:
        print(min_cost)

# Любая ошибка → некорректный ввод
except:
    print("Incorrect input")