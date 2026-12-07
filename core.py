
import requests
import sympy as sp


def solve_math(expr: str) -> str:
    try:
        expr = expr.strip()
        if "=" in expr:
            left_str, right_str = expr.split("=", 1)
            x = sp.Symbol("x")
            eq = sp.Eq(sp.sympify(left_str), sp.sympify(right_str))
            sol = sp.solve(eq, x)
            return f"Решение: x = {sol}"
        else:
            res = sp.sympify(expr).evalf()
            return f"Результат: {res}"
    except Exception as e:
        return f"Ошибка в выражении: {e}"


def get_weather(city: str) -> str:
    try:
        city = city.strip()
        url = f"https://wttr.in/{city}?format=j1"
        resp = requests.get(url, timeout=10)
        data = resp.json()
        current = data["current_condition"][0]
        temp = current["temp_C"]
        feels_like = current["FeelsLikeC"]
        wind = current["windspeedKmph"]
        humidity = current["humidity"]
        return (
            f"Погода в городе {city.capitalize()}:\n"
            f"Температура: {temp}°C (ощущается как {feels_like}°C)\n"
            f"Ветер: {wind} км/ч | Влажность: {humidity}%"
        )
    except Exception:
        return "Не удалось получить погоду. Проверь название города или интернет."


def main():
    while True:
        print("\n--- ТЕРМИНАЛ v1.0 ---")
        print("1 - Решить пример или уравнение")
        print("2 - Узнать погоду в любом городе")
        print("0 - Выход")

        choice = input("Выбери режим: ").strip()

        if choice == "1":
            expr = input("Введи пример (например: (25*4 + 18)/2 или 2*x + 5 = 17): ")
            print(solve_math(expr))
        elif choice == "2":
            city = input("Введи город (например: Bishkek): ")
            print(get_weather(city))
        elif choice == "0":
            break
        else:
            print("Неверный выбор, попробуй ещё раз.")


if __name__ == "__main__":
    main()