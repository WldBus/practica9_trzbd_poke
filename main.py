import pandas as pd

import engine

_BACK = frozenset(
    {
        "",
        "м",
        "меню",
        "назад",
        "..",
        "-",
        "0",
    }
)

_QUIT = frozenset({"выход", "exit", "quit", "q"})


def _is_back(s: str) -> bool:
    return s.strip().lower() in _BACK


def _line(prompt: str) -> str:
    return input(prompt).strip()


def _divider() -> None:
    print("-" * 48)


def _print_main_menu() -> None:
    print()
    _divider()
    print("  Главное меню покемонов")
    _divider()
    print("  1  Рекомендации покемонов по запросу (топ-5, очки и % от лидера)")
    print("  2  Поиск покемона по имени в базе")
    print("  3  Самые слабые покемоны по сумме статов")
    print("  4  Отзыв о покемоне (reviews.json)")
    print("  5  Отфильтровать покемонов по характеристике")
    print("  6  Экспорт сводки по покемонам в CSV")
    print("  0  Выход из программы")
    _divider()
    print("  Номер пункта про покемонов и Enter. В подрежиме пустой Enter или меню/назад — возврат в меню покемонов.")
    print("  Веб про покемонов: python app.py")
    _divider()


def print_recommendation_block(query: str) -> None:
    results = engine.recommend(query, top_k=5)
    if not results:
        print("Нет данных о покемонах.")
        return
    print(f"\nЗапрос о покемоне: {query!r}\nПодходящие покемоны:")
    if engine.is_vague_recommendation_query(query):
        print("  [!] Про покемона мало сказано — топ покемонов почти случайный.\n")
    print(
        "  Очки покемона считаются по коду из лекции + random в конце.\n"
        "  % от лидера — деление на максимальный балл среди всех покемонов в этом прогоне.\n"
    )
    for i, p in enumerate(results, 1):
        t2 = p["type2"] or ""
        print(f"  {i}. Покемон {p['name'].upper()}")
        print(f"     Тип покемона: {p['type1']} {t2}".strip())
        print(
            f"     HP покемона {p['hp']} | Атака покемона {p['attack']} | Защита покемона {p['defense']} | "
            f"Сп.атк покемона {p['sp_attack']} | Сп.защ покемона {p['sp_defense']} | Скорость покемона {p['speed']}"
        )
        print(f"     Очки покемона: {p['score']:.1f}  |  % от лидера среди покемонов: {p['percent']:.1f}%\n")


def loop_recommendations() -> None:
    print("\n>>> Рекомендации покемонов")
    print(
        "  Типы в запросе: огонь, огненный, fire; вода, водный, water; трава, травяной, grass; "
        "электричество, электрический, electric; псих, психический, psychic; дракон, dragon.\n"
        "  Роли: сильный, strong, мощный; быстрый, fast, скоростной; живучий, tank, выносливый; "
        "умный, smart, интеллектуальный.\n"
        "  Запрос — топ-5 покемонов; «случайный»/random — случайный покемон. Enter/меню/назад — в главное меню покемонов.\n"
    )
    while True:
        q = _line("Запрос о покемоне> ")
        if _is_back(q):
            print("Возврат в главное меню покемонов.")
            return
        if q.lower() in ("случайный", "random"):
            row = engine.get_df().sample(1).iloc[0]
            t2 = row["type2"] if pd.notna(row.get("type2")) else ""
            print(f"Случайный покемон: {row['name']} | тип {row['type1']} {t2}\n")
            continue
        print_recommendation_block(q)


def loop_search_name() -> None:
    print("\n>>> Поиск покемона по имени")
    print("  Фрагмент имени покемона латиницей — таблица покемонов. Пустой Enter — в меню покемонов.\n")
    while True:
        frag = _line("Фрагмент имени покемона> ")
        if _is_back(frag):
            print("Возврат в главное меню покемонов.")
            return
        sub = engine.search_by_name(frag)
        if sub.empty:
            print("Покемонов не нашли. Попробуйте другой фрагмент имени покемона.\n")
            continue
        print(f"Найдено покемонов: {len(sub)}")
        cols = ["name", "type1", "type2", "hp", "attack", "speed"]
        print(sub[cols].head(15).to_string(index=False))
        if len(sub) > 15:
            print("(... показаны первые 15 покемонов)")
        print()


def show_weak_once() -> None:
    weak = engine.top_weak(5)
    print("\nСамые слабые покемоны (сумма всех шести статов покемона):")
    for i, p in enumerate(weak, 1):
        t2 = p["type2"] or ""
        print(f"  {i}. Покемон {p['name']} — сумма {p['total']} | тип покемона {p['type1']} {t2}")
    print()


def loop_weak() -> None:
    print("\n>>> Слабые покемоны")
    print("  Список покемонов. Enter — обновить список покемонов, меню/назад/.. — в главное меню покемонов.\n")
    while True:
        show_weak_once()
        s = _line("> ")
        if s.strip().lower() in ("меню", "назад", "..", "м", "-", "0"):
            print("Возврат в главное меню покемонов.")
            return


def loop_review() -> None:
    print("\n>>> Отзыв о покемоне")
    print("  Имя покемона (как в csv) и текст отзыва о покемоне — в reviews.json. Пустой Enter на имени — в меню покемонов.\n")
    while True:
        name = _line("Имя покемона> ")
        if _is_back(name):
            print("Возврат в главное меню покемонов.")
            return
        text = _line("Текст отзыва о покемоне> ")
        if _is_back(text):
            print("Отзыв о покемоне не сохранён. Введите имя покемона снова или Enter — в меню.\n")
            continue
        if engine.add_review(name, text):
            print("Отзыв о покемоне сохранён.\n")
        else:
            print("Такого покемона нет. Проверьте имя покемона.\n")
        again = _line("Ещё отзыв о покемоне? (y/д — да, Enter — в меню)> ").lower()
        if _is_back(again) or again not in ("y", "д", "yes", "да", "+"):
            print("Возврат в главное меню покемонов.")
            return


def loop_range() -> None:
    print("\n>>> Фильтр покемонов по характеристике")
    print("  Характеристика покемона, минимум, максимум. Пустой Enter — в меню покемонов.\n")
    while True:
        stat_in = _line("Стат покемона> ")
        if _is_back(stat_in):
            print("Возврат в главное меню покемонов.")
            return
        stat = engine.resolve_stat_key(stat_in) or (
            stat_in.lower() if stat_in.lower() in engine.NUM_STATS else None
        )
        if not stat:
            print("Неизвестная характеристика покемона. Повторите или Enter — в меню покемонов.\n")
            continue
        vmin = _line("Минимум> ")
        if _is_back(vmin):
            print("Возврат в главное меню покемонов.")
            return
        vmax = _line("Максимум> ")
        if _is_back(vmax):
            print("Возврат в главное меню покемонов.")
            return
        try:
            a = float(vmin.replace(",", "."))
            b = float(vmax.replace(",", "."))
        except ValueError:
            print("Нужны два числа для фильтра покемонов.\n")
            continue
        lo, hi = (a, b) if a <= b else (b, a)
        res = engine.filter_by_stat_range(stat, lo, hi)
        if res.empty:
            print("Нет покемонов в этом диапазоне.\n")
        else:
            print(res[["name", stat]].head(20).to_string(index=False))
            if len(res) > 20:
                print(f"(всего покемонов: {len(res)}, показано 20)")
            print()


def cmd_export() -> None:
    print("  Файл pokemon_stats_export.csv со сводкой по покемонам в папке с проектом.")
    path = engine.export_stats_csv()
    print(f"\nФайл записан: {path}\n")


def main() -> None:
    n = len(engine.get_df())
    print("\n" + "=" * 48)
    print("  Покедекс покемонов")
    print(f"  Покемонов в базе: {n}")
    print("=" * 48)

    while True:
        _print_main_menu()
        choice = _line("Ваш выбор (покемоны)> ")

        if choice == "0":
            print("До свидания, до встречи с покемонами!")
            break
        if _is_back(choice) or not choice:
            print("Укажите номер пункта про покемонов 0–6.")
            continue
        if choice.lower() in _QUIT:
            print("До свидания, до встречи с покемонами!")
            break

        if choice == "1":
            loop_recommendations()
        elif choice == "2":
            loop_search_name()
        elif choice == "3":
            loop_weak()
        elif choice == "4":
            loop_review()
        elif choice == "5":
            loop_range()
        elif choice == "6":
            cmd_export()
        else:
            print("Нет такого пункта меню покемонов. Введите цифру от 0 до 6.")


if __name__ == "__main__":
    main()
