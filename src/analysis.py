from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .load_data import load_data


PROJECT_DIR = Path(__file__).resolve().parent.parent

WEATHER_NAMES = {
    "drizzle": "Морось",
    "rain": "Дождь",
    "sun": "Солнечно",
    "snow": "Снег",
    "fog": "Туман"
}


def average(numbers):
    return sum(numbers) / len(numbers)


def average_by_group(days, column):
    groups = {}
    for day in days:
        group = day[column]
        if group not in groups:
            groups[group] = []
        groups[group].append(day["temp_max"])

    averages = {}
    for group in groups:
        averages[group] = average(groups[group])
    return averages


def average_range(days):
    differences = []
    for day in days:
        difference = day["temp_max"] - day["temp_min"]
        differences.append(difference)
    return average(differences)


def make_answers(days, temp_max, by_month, by_weather):
    warmest = days[0]["weather"]
    for weather in by_weather:
        if by_weather[weather] > by_weather[warmest]:
            warmest = weather

    name = WEATHER_NAMES.get(warmest, warmest)
    lines = []
    lines.append(f"Строк прочитано из CSV: {len(days)}")
    lines.append(f"Средний дневной максимум: {average(temp_max):.2f} °C")
    lines.append(f"Самая тёплая категория: {name} ({by_weather[warmest]:.2f} °C)")

    lines.append("\nСредний дневной максимум по месяцам")
    for month in sorted(by_month):
        lines.append(f"  {month} — {by_month[month]:.2f} °C")

    lines.append("\nСравнение солнечных и дождливых дней")
    if "sun" in by_weather and "rain" in by_weather:
        sun = by_weather["sun"]
        rain = by_weather["rain"]
        lines.append(f"  Солнечные дни — {sun:.2f} °C")
        lines.append(f"  Дождливые дни — {rain:.2f} °C")
        lines.append(f"  Разница (солнечные минус дождливые) — {sun - rain:+.2f} °C")
    else:
        lines.append("  Для сравнения нужны наблюдения обоих типов.")

    lines.append(f"\nСредний суточный перепад: {average_range(days):.2f} °C")
    return "\n".join(lines)


def print_numpy_results(temp_min, temp_max):
    values = np.array(temp_max)
    print("\nNumPy")
    print("Форма массива дневных максимумов:", values.shape)
    print(f"Среднее: {values.mean():.2f} °C")
    print(f"Максимум: {values.max():.2f} °C")

    above_average = values[values > values.mean()]
    print("Число значений выше среднего:", len(above_average))

    table = np.column_stack((temp_min, temp_max))
    print("Форма таблицы (минимум, максимум):", table.shape)
    print("Первые три строки и два столбца:")
    print(table[:3, :2])


def save_chart(fig, ax, title, x_label, y_label, filename):
    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    fig.savefig(PROJECT_DIR / "charts" / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def draw_charts(temp_min, temp_max, by_month, by_weather):
    charts = PROJECT_DIR / "charts"
    charts.mkdir(exist_ok=True)

    months = sorted(by_month)
    temperatures = []
    for month in months:
        temperatures.append(by_month[month])

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(months, temperatures)
    ax.set_xticks(months[::6])
    save_chart(fig, ax, "Дневной максимум по месяцам",
               "Месяц", "Средний максимум, °C", "by_month.png")

    labels = []
    for weather in by_weather:
        labels.append(WEATHER_NAMES.get(weather, weather))

    fig, ax = plt.subplots()
    ax.bar(labels, list(by_weather.values()))
    ax.set_ylim(bottom=0)
    save_chart(fig, ax, "Дневной максимум по типам погоды",
               "Тип погоды", "Средний максимум, °C", "by_weather.png")

    fig, ax = plt.subplots()
    ax.hist(temp_max, bins=16)
    save_chart(fig, ax, "Распределение дневных максимумов",
               "Дневной максимум, °C", "Число дней", "temperature_histogram.png")

    fig, ax = plt.subplots()
    ax.scatter(temp_min, temp_max, s=12, alpha=0.4)
    save_chart(fig, ax, "Минимум и максимум температуры за день",
               "Дневной минимум, °C", "Дневной максимум, °C", "temperature_scatter.png")


def main():
    days = load_data(PROJECT_DIR / "data" / "source.csv")

    temp_min = []
    temp_max = []
    for day in days:
        temp_min.append(day["temp_min"])
        temp_max.append(day["temp_max"])

    by_month = average_by_group(days, "month")
    by_weather = average_by_group(days, "weather")
    answers = make_answers(days, temp_max, by_month, by_weather)

    results = PROJECT_DIR / "results"
    results.mkdir(exist_ok=True)
    with open(results / "answers.txt", "w", encoding="utf-8") as file:
        print(answers, file=file)
    print(answers)

    print_numpy_results(temp_min, temp_max)
    draw_charts(temp_min, temp_max, by_month, by_weather)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
