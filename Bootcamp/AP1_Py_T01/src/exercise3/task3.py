def dfs(matrix, used, i, j):
    # инициализация элементов
    stack = [(i, j)]

    # Отмечаем первую клетку как посещённую
    used[i][j] = True

    # сохраняем все клетки текущей фигуры
    cells = []

    # Пока есть клетки для обработки
    while stack:
        # Берём последнюю клетку из стека
        x, y = stack.pop()

        # Добавляем её в список клеток фигуры
        cells.append((x, y))

        # Проверяем 4 соседние клетки:
        # вверх, вниз, влево, вправо
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy

            # Проверяем, что сосед находится внутри матрицы
            if 0 <= nx < len(matrix) and 0 <= ny < len(matrix):
                # Если там 1 и клетка ещё не посещена,
                # то это часть текущей фигуры
                if matrix[nx][ny] == 1 and not used[nx][ny]:
                    used[nx][ny] = True
                    stack.append((nx, ny))

    # Возвращаем список всех клеток фигуры
    return cells

def is_square(cells):
    # Отдельно собираем все номера строк
    xs = [x for x, _ in cells]

    # Отдельно собираем все номера столбцов
    ys = [y for _, y in cells]

    # Высота прямоугольника, в который вписана фигура
    h = max(xs) - min(xs) + 1

    # Ширина прямоугольника, в который вписана фигура
    w = max(ys) - min(ys) + 1

    # Если количество клеток равно площади прямоугольника,
    # значит фигура полностью его заполняет => это квадрат
    return len(cells) == h * w


# Читаем матрицу из файла input.txt
with open("input.txt") as f:
    matrix = [list(map(int, line.split())) for line in f]

# Размер матрицы
n = len(matrix)

# Матрица посещённых клеток
used = [[False] * n for _ in range(n)]

# Счётчики квадратов и кругов
sq = 0
cr = 0

# Проходим по всей матрице
for i in range(n):
    for j in range(n):
        # Если нашли новую фигуру
        if matrix[i][j] == 1 and not used[i][j]:
            # Собираем все клетки этой фигуры
            cells = dfs(matrix, used, i, j)

            # Определяем тип фигуры
            if is_square(cells):
                sq += 1
            else:
                cr += 1

# Выводим количество квадратов и кругов
print(sq, cr)