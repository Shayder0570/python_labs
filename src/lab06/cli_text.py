"""Вывод файлов и статистика слов. Запуск: python3 -m src.lab06.cli_text."""

import argparse
import sys
from pathlib import Path

from src.lib.text import count_freq, normalize, tokenize, top_n


def positive_int(value: str) -> int:
    """Проверить положительное целое значение аргумента --top."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("ожидается целое положительное число") from None
    if number <= 0:
        raise argparse.ArgumentTypeError("число должно быть больше нуля")
    return number


def cat(input_path: str, numbered: bool = False) -> None:
    """Вывести UTF-8 файл построчно, сохранив переносы строк."""
    with Path(input_path).open(encoding="utf-8", newline="") as file:
        for number, line in enumerate(file, start=1):
            if numbered:
                sys.stdout.write(f"{number}\t")
            sys.stdout.write(line)


def stats(input_path: str, top: int = 5) -> None:
    """Прочитать текст и вывести общее число слов, уникальные слова и топ."""
    text = Path(input_path).read_text(encoding="utf-8")
    tokens = tokenize(normalize(text))
    frequencies = count_freq(tokens)
    print(f"Всего слов: {len(tokens)}")
    print(f"Уникальных слов: {len(frequencies)}")
    print(f"Топ-{top}:")
    for word, count in top_n(frequencies, top):
        print(f"{word}:{count}")


def build_parser() -> argparse.ArgumentParser:
    """Создать парсер подкоманд cat и stats."""
    parser = argparse.ArgumentParser(description="Вывод файлов и частоты слов")
    subparsers = parser.add_subparsers(dest="command", required=True)

    cat_parser = subparsers.add_parser("cat", help="вывести содержимое файла")
    cat_parser.add_argument("--input", required=True, help="путь к файлу UTF-8")
    cat_parser.add_argument("-n", action="store_true", help="нумеровать строки с 1")

    stats_parser = subparsers.add_parser("stats", help="подсчитать частоты слов")
    stats_parser.add_argument("--input", required=True, help="путь к тексту UTF-8")
    stats_parser.add_argument(
        "--top", type=positive_int, default=5,
        help="количество слов в топе, больше нуля (по умолчанию: 5)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Обработать аргументы и ошибки пользовательского ввода."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "cat":
            cat(args.input, args.n)
        else:
            stats(args.input, args.top)
    except FileNotFoundError:
        parser.error(f"Входной файл не найден: {args.input}")
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(f"Не удалось обработать файл: {error}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
