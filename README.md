# Поиск букмекерских вилок (консольный)

Консольное приложение для поиска букмекерских вилок среди букмекерских контор через **The Odds API**.

## Как это работает

1. Приложение получает коэффициенты от букмекерских контор через The Odds API.
2. Для каждого события сравнивает коэффициенты на **победу в матче (1X2)** — это однозначный рынок, правила расчёта которого одинаковы во всех конторах.
3. Находит вилки — ситуации, когда можно поставить на все исходы в разных конторах и гарантированно получить прибыль.
4. Выводит топ-10 самых выгодных вилок в консоль.

## Требования

- Python 3.10+
- API-ключ The Odds API (бесплатно на [the-odds-api.com](https://the-odds-api.com))

## Установка

### Шаг 1. Клонирование репозитория

```bash
git clone https://github.com/v1lge/bet_arbitrage_bot.git
cd bet_arbitrage_bot
```

### Шаг 2. Создание виртуального окружения

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Шаг 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 4. Настройка

Создайте файл `.env` в корне проекта:

```env
ODDS_API_KEY=ваш_ключ_The_Odds_API
```

- **ODDS_API_KEY** — API-ключ, получите бесплатно на [the-odds-api.com](https://the-odds-api.com)

### Шаг 5. Запуск

```bash
python run.py
```

## Использование

```bash
# Найти топ-10 вилок (по умолчанию)
python run.py

# Найти топ-20 вилок
python run.py --top 20

# Только вилки с прибылью >= 0.5%
python run.py --min-profit 0.5
```

## Структура проекта

```
bet_arbitrage_bot/
├── .env                    # Конфигурация (API-ключ)
├── .gitignore              # Исключения для git
├── requirements.txt        # Зависимости
├── run.py                  # Точка входа (консоль)
├── arbitrage/
│   ├── calculator.py       # Поиск вилок
│   └── __init__.py
├── config/
│   ├── settings.py         # Настройки приложения
│   └── __init__.py
├── database/
│   └── models.py           # Модели данных
└── parsers/
    ├── base.py             # Базовый класс парсера
    ├── odds_api.py         # Парсер The Odds API
    └── __init__.py
```

## Настройка букмекеров

По умолчанию приложение использует следующие букмекерские конторы (поддерживаются The Odds API в регионе "eu"):

- `marathonbet` — Марафон
- `onexbet` — 1xBet
- `pinnacle` — Pinnacle
- `betfair_ex_eu` — Betfair
- `williamhill` — William Hill
- `betsson` — Betsson
- `nordicbet` — NordicBet
- `coolbet` — Coolbet
- `unibet_fr` / `unibet_se` / `unibet_nl` — Unibet
- `betclic_fr` — Betclic
- `sport888` — 888sport
- `tipico_de` — Tipico
- `winamax_de` / `winamax_fr` — Winamax
- `leovegas_se` — LeoVegas
- `codere_it` — Codere
- `everygame` — Everygame
- `betonlineag` — BetOnline
- `mybookieag` — MyBookie
- `matchbook` — Matchbook
- `gtbets` — GTbets
- `pmu_fr` — PMU

Список можно изменить в `config/settings.py` (переменная `BOOKMAKERS`).

## Почему только рынок 1X2?

В разных букмекерских конторах правила расчёта некоторых рынков могут отличаться (например, тоталы раундов в ММА). Чтобы избежать ложных вилок, приложение использует только **победу в матче (1X2)** — этот рынок рассчитывается одинаково во всех конторах.

## Ограничения бесплатного тарифа The Odds API

- 500 запросов в месяц
- Обновление коэффициентов раз в 60 секунд
- До 30 видов спорта

Для более частого обновления можно приобрести платный тариф на [the-odds-api.com](https://the-odds-api.com).