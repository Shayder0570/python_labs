## ЛР6 — Консольные команды с argparse

Команды запускаются из папки `python_labs`. Первые две работают с текстом, остальные вызывают конвертеры из ЛР5.

На скриншотах видны пути из копии на рабочем столе. Здесь те же примеры CSV и JSON лежат в `data/samples/lab06`, а результаты — в `data/out/lab06`. Команды ниже используют эти папки.

### * Задание 1 — Вывод файла

#### Команда `cat` читает файл из `--input` построчно. Флаг `-n` добавляет слева номера строк, начиная с единицы.

```bash
python3 -m src.lab06.cli_text cat --input data/samples/lab06/people.csv -n
```

![Вывод файла с номерами строк](https://github.com/Shayder0570/python_labs/blob/main/images/lab06/ex01.png)

### * Задание 2 — Частота слов

#### Команда `stats` считает слова в файле и показывает, сколько раз встретилось каждое слово из первой пятёрки. Параметр `--top` меняет размер списка.

```bash
python3 -m src.lab06.cli_text stats --input data/samples/people.txt --top 5
```

В файле 18 слов. Чаще всего встречается «python» — 4 раза. При одинаковой частоте слова идут по алфавиту.

![Подсчёт слов](https://github.com/Shayder0570/python_labs/blob/main/images/lab06/ex02.png)

### * Задание 3 — Конвертация файлов

#### У каждой команды два обязательных параметра. В `--in` указываем исходный файл, в `--out` — куда сохранить результат.

```bash
python3 -m src.lab06.cli_convert json2csv --in data/samples/lab06/people.json --out data/out/lab06/people.csv
python3 -m src.lab06.cli_convert csv2json --in data/samples/lab06/people.csv --out data/out/lab06/people.json
python3 -m src.lab06.cli_convert csv2xlsx --in data/samples/lab06/people.csv --out data/out/lab06/people.xlsx
```

Первая команда записывает список людей в [таблицу CSV](../../data/out/lab06/people.csv). Вторая собирает строки таблицы в [список JSON](../../data/out/lab06/people.json). Третья переносит заголовок и три строки с данными на лист `Sheet1` в [книге Excel](../../data/out/lab06/people.xlsx).

![Три запуска конвертера](https://github.com/Shayder0570/python_labs/blob/main/images/lab06/ex03.png)

### * Задание 4 — Справка

#### Если добавить `--help` после названия подкоманды, программа выведет подсказку с её параметрами.

```bash
python3 -m src.lab06.cli_text cat --help
python3 -m src.lab06.cli_text stats --help
python3 -m src.lab06.cli_convert json2csv --help
python3 -m src.lab06.cli_convert csv2json --help
python3 -m src.lab06.cli_convert csv2xlsx --help
```

![Справка по командам](https://github.com/Shayder0570/python_labs/blob/main/images/lab06/ex04.png)

Например, у `cat` флаг `-n` можно пропустить. Если пропустить обязательный `--input`, `argparse` выведет сообщение об ошибке. Если файл по указанному пути отсутствует, программа напишет «Входной файл не найден».

![Примеры ошибок в терминале](https://github.com/Shayder0570/python_labs/blob/main/images/lab06/errors.png)

### Как устроен код

- В [cli_text.py](cli_text.py) `add_subparsers()` задаёт действия `cat` и `stats`. Метод `parse_args()` читает команду и параметры из терминала. Затем `main()` вызывает нужную функцию.
- В `stats` за обработку текста отвечают [функции ЛР3](../lib/text.py). Сначала приводим слова к одному регистру, затем выделяем их из текста, считаем повторы и выбираем самые частые.
- В [cli_convert.py](cli_convert.py) параметр `--in` записывается в `args.input`, потому что `in` — ключевое слово Python. Каждая подкоманда вызывает соответствующую функцию ЛР5 с двумя путями.
- Для JSON и CSV используются `json_to_csv` и `csv_to_json`. Для Excel команда вызывает [csv_to_xlsx из xlsx_stdlib.py](../lab05/xlsx_stdlib.py). Эта версия собирает файл XLSX средствами стандартной библиотеки, поэтому ЛР6 можно запустить без установки `openpyxl`.
