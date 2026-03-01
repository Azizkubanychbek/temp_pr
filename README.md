# GRIB Weather Data API

## Назначение проекта

REST API на Python для визуализации метеорологических данных из GRIB-файлов (температура и давление) по региону **Центральной Азии**. API загружает данные, вырезает регион и возвращает PNG-изображения с картами.

## Зависимости

- Python 3.11+
- FastAPI, uvicorn
- xarray, cfgrib (чтение GRIB)
- matplotlib, cartopy (визуализация)

## Установка

```bash
cd project
pip install -r requirements.txt
```

## Запуск API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Или из корня проекта:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

API будет доступен по адресу: http://localhost:8000

Интерактивная документация: http://localhost:8000/docs

## Примеры запросов

### Температура

```bash
curl "http://localhost:8000/temperature?time=2026-01-30T00:00" --output temperature.png
```

Или в браузере:
```
http://localhost:8000/temperature?time=2026-01-30T00:00
```

### Давление

```bash
curl "http://localhost:8000/pressure?time=2026-01-30T00:00" --output pressure.png
```

### Параметр `time`

- **Формат:** ISO 8601 (например: `2025-01-01T00:00`, `2025-01-01T00:00:00`)
- **Обязателен** для обоих эндпоинтов
- Для прилагаемых GRIB-файлов доступно время: `2026-01-30T00:00`

### Обработка ошибок

| Ситуация | Код | Описание |
|----------|-----|----------|
| Параметр `time` отсутствует | 400 | «Параметр time обязателен» |
| Некорректный формат `time` | 400 | «Некорректный формат времени» |
| Запрошенное время отсутствует в данных | 404 | Сообщение с доступными временами |

## Структура проекта

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI приложение
│   ├── grib_utils.py    # Загрузка GRIB и выбор региона
│   └── visualization.py # Построение карт
├── data/
│   ├── temperature.grib
│   └── pressure.grib
├── requirements.txt
└── README.md
```
