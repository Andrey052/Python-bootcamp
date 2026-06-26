import json

# Проверка, что список корректный
def is_valid_list(lst):
    # Должен быть список
    if not isinstance(lst, list):
        return False

    # Проверяем каждый элемент списка
    for item in lst:
        # проверка типа объекта
        if not isinstance(item, dict):
            return False

        # В обькте должны быть поля title и year
        if "title" not in item or "year" not in item:
            return False

        # year должен быть числом
        if not isinstance(item["year"], int):
            return False

    return True

# Слияние двух отсортированных списков
def merge(list1, list2):
    result = []

    # Индексы для прохода по спискам
    i = 0
    j = 0

    # Пока не дошли до конца одного из списков
    while i < len(list1) and j < len(list2):

        # Сравниваем года
        if list1[i]["year"] <= list2[j]["year"]:
            result.append(list1[i])
            i += 1
        else:
            result.append(list2[j])
            j += 1

    # Добавляем оставшиеся элементы
    result.extend(list1[i:])
    result.extend(list2[j:])

    return result

try:
    # Читаем файл
    with open("input.txt", "r", encoding="utf-8") as f:
        content = f.read()

    # Проверка на пустой файл
    if not content.strip():
        print("Empty file")
        exit()

    # Преобразование строки JSON
    try:
        data = json.loads(content)
    except:
        print("Incorrect JSON")
        exit()

    # Проверяем наличие нужных ключей
    if "list1" not in data or "list2" not in data:
        print("Incorrect JSON")
        exit()

    # Проверяем структуру списков
    if not is_valid_list(data["list1"]) or not is_valid_list(data["list2"]):
        print("Incorrect JSON")
        exit()

    # Объединяем списки
    result = {
        "list0": merge(data["list1"], data["list2"])
    }

    # Выводим результат в формате JSON
    print(json.dumps(result, indent=4))

# Если файл не найден
except FileNotFoundError:
    print("Incorrect JSON")