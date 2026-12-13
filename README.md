# Домашнее задание 6 — статический анализ и CI

В проекте исправлены ошибки исходного Python-клиента. Проверки запускаются в порядке из задания: Black, Flake8, когнитивная сложность, Pyrefly, Vulture, Bandit, затем pytest. Результат каждого шага записывается в `report/static-analysis.md`.

## Локальный запуск

Нужны Python 3.12+ и Java 17+ (JAR сервера собран для Java 17).

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python scripts/run_checks.py
```

Системные тесты сами выбирают свободный локальный порт, запускают Java-сервер с временной базой и завершают его после проверки. Переменная `SERVER_URL` позволяет проверить уже запущенный сервер вместо локального JAR.

## GitHub Actions

Workflow `.github/workflows/static-analysis.yml` запускается на `push` и `pull_request`. Он устанавливает зависимости и Java 17, выполняет `scripts/run_checks.py`, добавляет отчёт в сводку job и загружает `report/static-analysis.md` как artifact `static-analysis-report`. Если проверка не прошла, runner сохраняет вывод уже выполненных шагов и завершает job с ошибкой.

Анализ причин и изменений находится в `REPORT.md`. В `vulture_whitelist.py` указан один публичный класс, который импортируется тестами и потому выглядит неиспользуемым при сканировании только `src`.
