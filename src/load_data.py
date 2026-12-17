import csv
from datetime import date
from math import isfinite


def load_data(filename):
    days = []

    with open(filename, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                day = date.fromisoformat(row["date"])
                temp_min = float(row["temp_min"])
                temp_max = float(row["temp_max"])
                weather = row["weather"]
            except KeyError as error:
                raise ValueError(f"В CSV нет столбца {error}.")
            except (ValueError, TypeError):
                raise ValueError(f"Проверьте дату и температуры в строке {reader.line_num}.")

            if not isfinite(temp_min) or not isfinite(temp_max) or temp_min > temp_max:
                raise ValueError(f"Ошибка в температуре в строке {reader.line_num}.")
            if not weather or not weather.strip():
                raise ValueError(f"В строке {reader.line_num} нет типа погоды.")

            days.append({
                "month": day.strftime("%Y-%m"),
                "temp_min": temp_min,
                "temp_max": temp_max,
                "weather": weather.strip()
            })

    if not days:
        raise ValueError("В CSV нет данных.")

    return days
