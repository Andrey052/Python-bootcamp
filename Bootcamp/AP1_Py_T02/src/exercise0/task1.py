import math
import random
import time
import multiprocessing as mp
from typing import List, Dict, Tuple

# настроение экзаменаторов
BAD = "bad"
NEUTRAL = "neutral"
GOOD = "good"

# пол студентов и экзаменаторов
MALE = "М"
FEMALE = "Ж"

# статутс сдачи
IN_LINE = "Очередь"
SUCCESS = "Сдал"
FAIL = "Провалил"

# Читаем файл со списком людей
def read_people_file(filename: str) -> List[Tuple[str, str]]:
    result = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: # Проверка пустых строк
                continue
            parts = line.split()
            if len(parts) < 2: # Проверка на имя и пол.
                raise ValueError(f"Некорректная строка в {filename!r}: {line!r}")
            name, gender = parts[0], parts[1]
            result.append((name, gender))
    return result

# Читаем файл с вопросами, возвращает список строк
def read_questions_file(filename: str) -> List[str]:
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

# Форматируем данные в виде таблицы
def format_table(headers: List[str], rows: List[List[str]]) -> str:
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    # Создаем границы таблицы
    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    header_line = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    # Собираем таблицу
    lines = [border, header_line, border]
    for row in rows:
        lines.append("| " + " | ".join(str(row[i]).ljust(widths[i]) for i in range(len(row))) + " |")
    lines.append(border)
    return "\n".join(lines)

# Используем золотое сечение
def golden_weights(word_count: int, gender: str) -> List[float]:
    if word_count <= 0:
        return []
    if word_count == 1:
        return [1.0]

    phi = (1 + math.sqrt(5)) / 2
    remaining = 1.0
    weights = []
    # Распределяем слова по принципу золотого сечения
    for _ in range(word_count - 1):
        w = remaining / phi
        weights.append(w)
        remaining -= w
    weights.append(remaining)
    # Для женщин порядок слов обратный
    if gender == FEMALE:
        weights.reverse()

    total = sum(weights)
    return [w / total for w in weights]

# Выбираем случайное слово
def weighted_choice_from_words(words: List[str], original_weights: List[float], available_indices: List[int]) -> str:
    sub_words = [words[i] for i in available_indices]
    sub_weights = [original_weights[i] for i in available_indices]
    return random.choices(sub_words, weights=sub_weights, k=1)[0]

# Студент отвечает на вопрос, выбирая одно слово из вопроса.
#     Выбор зависит от пола студента
def student_answer(question: str, gender: str) -> str:
    words = question.split()
    weights = golden_weights(len(words), gender)
    return random.choices(words, weights=weights, k=1)[0]

# Экзаменатор определяет множество "правильных" слов-ответов
def examiner_correct_answers(question: str, gender: str) -> set:
    words = question.split()
    weights = golden_weights(len(words), gender)
    selected = set()
# # Выбираем первое слово
    available_indices = list(range(len(words)))
    first = weighted_choice_from_words(words, weights, available_indices)
    selected.add(first)
#  вероятностью 1/3 добавляем еще слова
    while len(selected) < len(words) and random.random() < (1 / 3):
        available_indices = [i for i, w in enumerate(words) if w not in selected]
        nxt = weighted_choice_from_words(words, weights, available_indices)
        selected.add(nxt)

    return selected

# Проводит экзамен для студента по заданным вопросам
def evaluate_exam(student_gender: str, examiner_gender: str, question_indices: List[int], questions: List[str]) -> Tuple[bool, List[int]]:
    correct_questions = []
    correct_count = 0
    wrong_count = 0

    for q_idx in question_indices:
        question = questions[q_idx]
        answer = student_answer(question, student_gender) # Ответ студента
        correct_set = examiner_correct_answers(question, examiner_gender) # Правильные ответы

        if answer in correct_set:
            correct_count += 1
            correct_questions.append(q_idx)
        else:
            wrong_count += 1

    return correct_count > wrong_count, correct_questions

# Экзаменатор принимает финальное решение, учитывая:
def choose_final_status(objective_passed: bool) -> str:
    mood = random.choices(
        [BAD, NEUTRAL, GOOD],
        weights=[1 / 8, 5 / 8, 1 / 4],
        k=1
    )[0]

    if mood == BAD:
        return FAIL # Плохое настроение - всегда провал
    if mood == GOOD:
        return SUCCESS # Хорошее - всегда успех
    return SUCCESS if objective_passed else FAIL

# Обновляем состояние экзаменатора
def set_examiner_state(examiner_states, examiner_id: int, **updates):
    state = dict(examiner_states[examiner_id])
    state.update(updates)
    examiner_states[examiner_id] = state

# Обновляем состояние студента
def set_student_state(student_states, student_id: int, **updates):
    state = dict(student_states[student_id])
    state.update(updates)
    student_states[student_id] = state

# Экзаменатор может уйти на обед
def maybe_take_lunch(examiner_id: int, examiner_name: str, examiner_states, global_start: float):
    state = dict(examiner_states[examiner_id])
    if state["taken_lunch"]: # Уже обедал
        return

    elapsed = time.time() - global_start
    if elapsed >= 30: # Через 30 секунд
        set_examiner_state(
            examiner_states,
            examiner_id,
            current_student="-", # Никого не принимает
            taken_lunch=True,
        )
        time.sleep(random.uniform(12, 18))


def worker(
    examiner_id: int,
    examiner_name: str,
    examiner_gender: str,
    students_meta: Dict[int, Dict],
    questions: List[str],
    queue_ids,
    queue_lock,
    student_states,
    examiner_states,
    question_stats,
    question_lock,
    global_start: float,
):
    while True:
        # Проверяем, не пора ли на обед
        maybe_take_lunch(examiner_id, examiner_name, examiner_states, global_start)

        # Берем следующего студента из очереди
        with queue_lock:
            if len(queue_ids) == 0:
                break
            student_id = queue_ids.pop(0)

        student_name = students_meta[student_id]["name"]
        student_gender = students_meta[student_id]["gender"]

        # Обновляем статус экзаменатора
        set_examiner_state(
            examiner_states,
            examiner_id,
            current_student=student_name,
        )

        # Выбираем 3 случайных вопроса
        if len(questions) >= 3:
            q_indices = random.sample(range(len(questions)), 3)
        else:
            q_indices = random.choices(range(len(questions)), k=3)

        # Время на экзамен зависит от имени экзаменатора
        duration = random.uniform(max(0.1, len(examiner_name) - 1), len(examiner_name) + 1)
        time.sleep(duration)

        # Проводим экзамен
        objective_passed, correct_questions = evaluate_exam(student_gender, examiner_gender, q_indices, questions)
        final_status = choose_final_status(objective_passed)
        finish_time = time.time() - global_start

        set_student_state(
            student_states,
            student_id,
            status=final_status,
            finish_time=finish_time,
            exam_duration=duration,
        )

        # Обновляем статистику экзаменатора
        ex_state = dict(examiner_states[examiner_id])
        students_count = ex_state["students_count"] + 1
        failed_count = ex_state["failed_count"] + (1 if final_status == FAIL else 0)

        set_examiner_state(
            examiner_states,
            examiner_id,
            current_student="-",
            students_count=students_count,
            failed_count=failed_count,
        )

        # Обновляем статистику по вопросам (сколько раз на них ответили правильно)
        with question_lock:
            for q_idx in correct_questions:
                question_stats[q_idx] = question_stats[q_idx] + 1

        # Еще раз проверка обед
        maybe_take_lunch(examiner_id, examiner_name, examiner_states, global_start)

    # Экзаменатор закончил работу
    set_examiner_state(
        examiner_states,
        examiner_id,
        current_student="-",
        finished=True,
        finish_time=time.time() - global_start,
    )


def render_during_exam(
    students_meta: Dict[int, Dict],
    student_states,
    examiners_meta: Dict[int, Dict],
    examiner_states,
    queue_ids,
    total_students: int,
    global_start: float,
) -> str:

    # Сортируем студентов: сначала в очереди, потом сдавшие, потом провалившие
    student_rows = []
    status_order = {IN_LINE: 0, SUCCESS: 1, FAIL: 2}

    for student_id in students_meta:
        meta = students_meta[student_id]
        state = dict(student_states[student_id])
        student_rows.append({
            "id": student_id,
            "name": meta["name"],
            "status": state["status"],
            "original_index": meta["original_index"],
        })

    student_rows.sort(key=lambda x: (status_order[x["status"]], x["original_index"]))

    students_table = format_table(
        ["Студент", "Статус"],
        [[row["name"], row["status"]] for row in student_rows]
    )

    # Таблица экзаменаторов
    examiner_rows = []
    for examiner_id in examiners_meta:
        meta = examiners_meta[examiner_id]
        state = dict(examiner_states[examiner_id])
        work_time = state["finish_time"] if state["finished"] else (time.time() - global_start)

        examiner_rows.append([
            meta["name"],
            state["current_student"],
            str(state["students_count"]),
            str(state["failed_count"]),
            f"{work_time:.2f}",
        ])

    examiners_table = format_table(
        ["Экзаменатор", "Текущий студент", "Всего студентов", "Завалил", "Время работы"],
        examiner_rows
    )

    remaining = sum(1 for student_id in students_meta if dict(student_states[student_id])["status"] == IN_LINE)
    elapsed = time.time() - global_start

    return (
        "Во время работы\n\n"
        + students_table
        + "\n\n"
        + examiners_table
        + f"\n\nОсталось в очереди: {remaining} из {total_students}"
        + f"\nВремя с момента начала экзамена: {elapsed:.2f}"
    )


def render_final(
    students_meta: Dict[int, Dict],
    student_states,
    examiners_meta: Dict[int, Dict],
    examiner_states,
    questions: List[str],
    question_stats,
    global_start: float,
) -> str:

    # Собираем данные о всех студентах
    all_students = []
    for student_id in students_meta:
        meta = students_meta[student_id]
        state = dict(student_states[student_id])
        all_students.append({
            "name": meta["name"],
            "status": state["status"],
            "finish_time": state["finish_time"],
            "original_index": meta["original_index"],
        })

    # Сортируем: сначала сдавшие, потом провалившие
    all_students.sort(key=lambda x: (0 if x["status"] == SUCCESS else 1, x["original_index"]))

    students_table = format_table(
        ["Студент", "Статус"],
        [[row["name"], row["status"]] for row in all_students]
    )

    # Данные об экзаменаторах
    examiner_rows = []
    examiner_infos = []
    for examiner_id in examiners_meta:
        meta = examiners_meta[examiner_id]
        state = dict(examiner_states[examiner_id])
        work_time = state["finish_time"]
        examiner_rows.append([
            meta["name"],
            str(state["students_count"]),
            str(state["failed_count"]),
            f"{work_time:.2f}",
        ])
        examiner_infos.append({
            "name": meta["name"],
            "students_count": state["students_count"],
            "failed_count": state["failed_count"],
            "work_time": work_time,
        })

    examiners_table = format_table(
        ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"],
        examiner_rows
    )
    # Общее время экзамена
    total_time = max((info["work_time"] for info in examiner_infos), default=0.0)

    # Лучшие студенты (сдавшие быстрее всех)
    passed = [s for s in all_students if s["status"] == SUCCESS]
    failed = [s for s in all_students if s["status"] == FAIL]

    best_students = []
    if passed:
        min_finish = min(s["finish_time"] for s in passed)
        best_students = [s["name"] for s in passed if abs(s["finish_time"] - min_finish) < 1e-9]

    # Лучшие экзаменаторы (наименьший процент проваливших)
    best_examiners = []
    valid_examiners = [e for e in examiner_infos if e["students_count"] > 0]
    if valid_examiners:
        best_ratio = min(e["failed_count"] / e["students_count"] for e in valid_examiners)
        best_examiners = [
            e["name"]
            for e in valid_examiners
            if abs((e["failed_count"] / e["students_count"]) - best_ratio) < 1e-12
        ]

    # Студенты к отчислению (провалившиеся быстрее всех)
    expelled_students = []
    if failed:
        min_fail_finish = min(s["finish_time"] for s in failed)
        expelled_students = [s["name"] for s in failed if abs(s["finish_time"] - min_fail_finish) < 1e-9]

    # Лучшие вопросы (на которые чаще всего отвечали правильно)
    question_counts = [question_stats[i] for i in range(len(questions))]
    best_questions = []
    if question_counts:
        max_correct = max(question_counts)
        best_questions = [questions[i] for i, cnt in enumerate(question_counts) if cnt == max_correct]

    # Успешен ли экзамен в целом (сдали более 85% студентов)
    exam_success = (len(passed) / len(all_students)) > 0.85 if all_students else False

    return (
        "После работы\n\n"
        + students_table
        + "\n\n"
        + examiners_table
        + f"\n\nВремя с момента начала экзамена и до момента его завершения: {total_time:.2f}"
        + f"\nИмена лучших студентов: {', '.join(best_students) if best_students else '-'}"
        + f"\nИмена лучших экзаменаторов: {', '.join(best_examiners) if best_examiners else '-'}"
        + f"\nИмена студентов, которых после экзамена отчислят: {', '.join(expelled_students) if expelled_students else '-'}"
        + f"\nЛучшие вопросы: {', '.join(best_questions) if best_questions else '-'}"
        + f"\nВывод: {'экзамен удался' if exam_success else 'экзамен не удался'}"
    )


def clear_screen():
    print("\033[H\033[J", end="")


def main():
    # Загрузка данных из файлов
    examiners_raw = read_people_file("examiners.txt")
    students_raw = read_people_file("students.txt")
    questions = read_questions_file("questions.txt")

    # Проверка, что данные не пустые
    if not examiners_raw:
        raise ValueError("Файл examiners.txt пуст.")
    if not students_raw:
        raise ValueError("Файл students.txt пуст.")
    if not questions:
        raise ValueError("Файл questions.txt пуст.")

    mp.freeze_support()

    # Создаем менеджер для разделяемых объектов между процессами
    manager = mp.Manager()
    queue_lock = manager.Lock() # Блокировка для очереди
    question_lock = manager.Lock() # Блокировка для статистики вопросов

    # Метаданные студентов
    students_meta = {
        i: {
            "name": name,
            "gender": gender,
            "original_index": i,
        }
        for i, (name, gender) in enumerate(students_raw)
    }

    # Метаданные экзаменаторов
    examiners_meta = {
        i: {
            "name": name,
            "gender": gender,
        }
        for i, (name, gender) in enumerate(examiners_raw)
    }

    # Разделяемые состояния
    student_states = manager.dict({
        i: {
            "status": IN_LINE,
            "finish_time": None,
            "exam_duration": None,
        }
        for i in students_meta
    })

    examiner_states = manager.dict({
        i: {
            "current_student": "-",
            "students_count": 0,
            "failed_count": 0,
            "taken_lunch": False,
            "finished": False,
            "finish_time": None,
        }
        for i in examiners_meta
    })

    question_stats = manager.dict({i: 0 for i in range(len(questions))})
    queue_ids = manager.list(list(students_meta.keys())) # Очередь студентов

    global_start = time.time() # Время начала экзамена

    # Запускаем процессы для каждого экзаменатора
    processes = []
    for examiner_id, meta in examiners_meta.items():
        p = mp.Process(
            target=worker,
            args=(
                examiner_id,
                meta["name"],
                meta["gender"],
                students_meta,
                questions,
                queue_ids,
                queue_lock,
                student_states,
                examiner_states,
                question_stats,
                question_lock,
                global_start,
            ),
        )
        processes.append(p)
        p.start()

    # Отображение live-статуса во время работы
    last_render = None
    try:
        while any(p.is_alive() for p in processes):
            current_render = render_during_exam(
                students_meta,
                student_states,
                examiners_meta,
                examiner_states,
                queue_ids,
                len(students_meta),
                global_start,
            )
            # Обновляем экран только если изменилось состояние
            if current_render != last_render:
                clear_screen()
                print(current_render, flush=True)
                last_render = current_render
            time.sleep(0.1)
    finally:
        # Ждем завершения всех процессов
        for p in processes:
            p.join()

    # Показываем финальный отчет
    final_render = render_final(
        students_meta,
        student_states,
        examiners_meta,
        examiner_states,
        questions,
        question_stats,
        global_start,
    )
    clear_screen()
    print(final_render)

if __name__ == "__main__":
    main()