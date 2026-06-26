import asyncio
import os
import urllib.request
import urllib.parse
from pathlib import Path

# Статусы загрузки файлов.
SUCCESS = "Успех"
FAIL = "Ошибка"
IN_PROCESS = "В процессе"

# Допустимые расширения изображений.
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp", "webp"}


class Link:
    # Класс, представляющий одну ссылку для загрузки.
    def __init__(self, url: str):
        self.url = url
        self.status = IN_PROCESS
        self.error = ""

    def get_row(self):
        # Возврат строки с данными ссылки для отображения в таблице.
        return [self.url, self.status]


class Downloader:
    # Класс для управления загрузкой изображений.
    def __init__(self, save_path: str):
        self.save_path = save_path
        self.links: list[Link] = []
        self.tasks: list[asyncio.Task] = [] # Асинхронная загрузка
        self.counter = 0 # Счетчик для генерации уникальных имен файлов
        self.lock = asyncio.Lock()

    async def get_next_filename(self, url: str) -> str:
        # Генерируем уникальное имя файла для сохраняемого изображения.
        async with self.lock:
            index = self.counter
            self.counter += 1

        # Определяем расширение файла из URL
        extension = self.get_extension(url)
        return os.path.join(self.save_path, f"file_{index}.{extension}")

    @staticmethod
    def get_extension(url: str) -> str:
        # Извлекаем расширение файла из URL. Если расширение не поддерживается или отсутствует, возвращает "jpg".
        # Разбираем URL на составные части
        parsed = urllib.parse.urlparse(url)
        # Получаем путь из URL и извлекаем расширение файла
        suffix = Path(parsed.path).suffix.lower().lstrip(".")
        # Возвращаем расширение, если оно в списке разрешенных, иначе "jpg"
        return suffix if suffix in ALLOWED_EXTENSIONS else "jpg"

    @staticmethod
    def sync_download(url: str) -> bytes: # Асинхронная функция загрузки одного изображения.
        with urllib.request.urlopen(url, timeout=30) as response:
            # Проверяем статус HTTP
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}")
            # Читаем и возвращаем содержимое
            return response.read()

    async def download(self, link: Link):
        try:
            # Получаем имя файла для сохранения
            filename = await self.get_next_filename(link.url)
            # Скачиваем содержимое
            content = await asyncio.to_thread(self.sync_download, link.url)

            # Сохраняем файл
            def write_file():
                with open(filename, "wb") as f:
                    f.write(content)

            await asyncio.to_thread(write_file)
            # Обновляем статус
            link.status = SUCCESS

        except Exception as e:
            link.status = FAIL
            link.error = str(e)

# Вывод о загрузках в виде таблицы.
    def print_summary(self):
        print("\nСводка об успешных и неуспешных загрузках\n")

        headers = ["Ссылка", "Статус"]
        rows = [link.get_row() for link in self.links]

        print(make_table(headers, rows))

# Создаем таблицу
def make_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [len(h) for h in headers]

    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    header_row = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"

    lines = [border, header_row, border]

    for row in rows:
        lines.append("| " + " | ".join(str(row[i]).ljust(widths[i]) for i in range(len(row))) + " |")

    lines.append(border)
    return "\n".join(lines)

# Запрос пути для сохранения файлов.
def ask_save_path() -> str:
    while True:
        path = input("Введите путь для сохранения файлов: ").strip()

        if not path:
            print("Путь не должен быть пустым.")
            continue

        try:
            os.makedirs(path, exist_ok=True)

            # Проверка
            if not os.path.isdir(path):
                print("Это не папка. Введите другой путь.")
                continue

            test_file = os.path.join(path, ".test_write_permission")
            with open(test_file, "wb") as f:
                f.write(b"test")
            os.remove(test_file)

            return path

        except Exception:
            print("Некорректный путь или нет доступа для записи. Введите другой путь.")


async def main():
    # Папка для сохранения
    save_path = ask_save_path()
    # Создаем загрузчик
    downloader = Downloader(save_path)

    # Цикл ввода ссылок
    while True:
        url = input("Введите ссылку на изображение (или пустую строку для завершения): ").strip()

        # Если вводим пустую строку - завершаем ввод
        if not url:
            break

        link = Link(url)
        downloader.links.append(link)

        task = asyncio.create_task(downloader.download(link))
        downloader.tasks.append(task)

    # Если есть задачи загрузки
    if downloader.tasks:
        unfinished = [task for task in downloader.tasks if not task.done()]
        if unfinished:
            print("Не все изображения еще загружены. Ожидание завершения загрузок...")

        await asyncio.gather(*downloader.tasks, return_exceptions=True)
    # Выводим итоговую таблицу
    downloader.print_summary()


if __name__ == "__main__":
    asyncio.run(main())