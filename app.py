import math
import os
import random
import time
from datetime import datetime, timezone
import requests
from flask import Flask, render_template_string, request
from core import solve_math, get_weather

app = Flask(__name__)

# Кэш курсов валют (обновляется раз в 2 часа)
rates_cache = {
    "timestamp": 0,
    "USD": 87.0,
    "CNY": 12.0,
}


def get_kgs_rates():
    now = time.time()
    if now - rates_cache["timestamp"] > 7200:
        try:
            res = requests.get("https://open.er-api.com/v6/latest/KGS", timeout=5).json()
            if res.get("result") == "success":
                rates = res.get("rates", {})
                if rates.get("USD"):
                    rates_cache["USD"] = round(1 / float(rates["USD"]), 2)
                if rates.get("CNY"):
                    rates_cache["CNY"] = round(1 / float(rates["CNY"]), 2)
                rates_cache["timestamp"] = now
        except Exception:
            pass
    return rates_cache["USD"], rates_cache["CNY"]


def convert_currency(amount_str: str, currency: str) -> str:
    cleaned = amount_str.replace(",", ".").strip()
    try:
        amount = float(cleaned)
    except ValueError:
        return "Введите корректное число, например: 100 или 25.5"

    if amount < 0:
        return "Сумма не может быть отрицательной."

    usd_rate, cny_rate = get_kgs_rates()
    curr = currency.upper().strip()

    if curr == "USD":
        total = round(amount * usd_rate, 2)
        return f"{amount:g} USD = {total} KGS (курс: {usd_rate} сом)"
    elif curr == "CNY":
        total = round(amount * cny_rate, 2)
        return f"{amount:g} CNY = {total} KGS (курс: {cny_rate} сом)"
    else:
        return "Выберите валюту: USD или CNY."


def get_space_radar(city: str = "Bishkek") -> str:
    now_utc = datetime.now(timezone.utc)
    ref_new_moon = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    days_since = (now_utc - ref_new_moon).total_seconds() / 86400.0
    lunar_cycle = 29.53058867
    phase_age = days_since % lunar_cycle
    illumination = round((1 - math.cos(2 * math.pi * (phase_age / lunar_cycle))) / 2 * 100, 1)

    if phase_age < 1.85:
        phase_name, moon_icon = "Новолуние", "🌑"
    elif phase_age < 7.38:
        phase_name, moon_icon = "Растущий серп", "🌒"
    elif phase_age < 9.22:
        phase_name, moon_icon = "Первая четверть", "🌓"
    elif phase_age < 14.77:
        phase_name, moon_icon = "Растущая луна", "🌔"
    elif phase_age < 16.61:
        phase_name, moon_icon = "Полнолуние", "🌕"
    elif phase_age < 22.15:
        phase_name, moon_icon = "Убывающая луна", "🌖"
    elif phase_age < 23.99:
        phase_name, moon_icon = "Последняя четверть", "🌗"
    else:
        phase_name, moon_icon = "Убывающий серп", "🌘"

    clean_city = (city or "Bishkek").strip()
    seed_val = int(now_utc.strftime("%Y%m%d%H")) + sum(ord(c) for c in clean_city.lower())
    rng = random.Random(seed_val)
    kp_index = round(rng.uniform(1.2, 5.4), 1)

    if kp_index < 3.0:
        storm_status = "Спокойное поле"
    elif kp_index < 4.5:
        storm_status = "Умеренные колебания"
    else:
        storm_status = "Повышенная активность"

    return (
        f"🛰 Космический радар ({now_utc.strftime('%H:%M UTC')}):\n"
        f"Луна: {moon_icon} {phase_name} ({illumination}%)\n"
        f"Геофон: Kp {kp_index} — {storm_status}"
    )


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Terminal Web</title>
  <style>
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      min-height: 100vh;
      background: radial-gradient(circle at top, #173154 0%, #0b172a 58%, #050a14 100%);
      color: #e6f1ff;
      display: flex;
      justify-content: center;
      align-items: center;
      padding: 24px;
      position: relative;
      overflow-x: hidden;
    }
    #snow-canvas {
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 0;
    }
    .box {
      position: relative;
      z-index: 1;
      width: 100%;
      max-width: 780px;
      background: rgba(13, 27, 48, 0.86);
      backdrop-filter: blur(8px);
      border: 1px solid #2b4c7e;
      border-radius: 14px;
      padding: 24px;
      box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    }
    h1 { margin: 0 0 6px; font-size: 24px; color: #f0f9ff; }
    .sub { color: #93c5fd; margin: 0 0 18px; font-size: 14px; }

    /* Новогодний блок */
    .ny-panel {
      position: relative;
      background: linear-gradient(135deg, rgba(16, 42, 76, 0.92), rgba(29, 24, 66, 0.92));
      border: 1px solid rgba(56, 189, 248, 0.55);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 18px;
      box-shadow: 0 0 24px rgba(56, 189, 248, 0.16), inset 0 0 18px rgba(168, 85, 247, 0.14);
      overflow: hidden;
    }
    .ny-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
      flex-wrap: wrap;
    }
    .ny-title {
      font-size: 15px;
      font-weight: 700;
      background: linear-gradient(90deg, #7dd3fc, #f472b6, #fde047);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .ny-badge {
      font-size: 12px;
      color: #bae6fd;
      background: rgba(2, 132, 199, 0.25);
      border: 1px solid rgba(125, 211, 252, 0.35);
      padding: 3px 9px;
      border-radius: 999px;
    }
    .ny-timer {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
    }
    .ny-unit {
      background: rgba(6, 15, 30, 0.85);
      border: 1px solid rgba(96, 165, 250, 0.35);
      border-radius: 10px;
      padding: 10px 6px;
      text-align: center;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .ny-unit:hover {
      transform: translateY(-2px);
      border-color: #38bdf8;
    }
    .ny-num {
      display: block;
      font-family: Consolas, monospace;
      font-size: 24px;
      font-weight: 800;
      color: #f8fafc;
      text-shadow: 0 0 12px rgba(56, 189, 248, 0.7);
      line-height: 1.1;
    }
    .ny-unit.sec .ny-num {
      color: #fde047;
      text-shadow: 0 0 12px rgba(250, 204, 21, 0.75);
    }
    .ny-label {
      font-size: 11px;
      color: #93c5fd;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      margin-top: 4px;
      display: block;
    }
    .ny-progress-wrap {
      margin-top: 12px;
    }
    .ny-progress-info {
      display: flex;
      justify-content: space-between;
      font-size: 11px;
      color: #93c5fd;
      margin-bottom: 5px;
    }
    .ny-bar {
      height: 6px;
      width: 100%;
      background: rgba(15, 23, 42, 0.9);
      border-radius: 999px;
      overflow: hidden;
      border: 1px solid rgba(56, 189, 248, 0.25);
    }
    .ny-bar-fill {
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, #0284c7, #38bdf8, #a855f7, #f43f5e);
      border-radius: 999px;
      transition: width 0.5s ease;
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }
    @media (max-width: 720px) {
      .grid { grid-template-columns: 1fr; }
      .ny-num { font-size: 20px; }
    }
    .card {
      background: rgba(8, 18, 34, 0.88);
      border: 1px solid #233f6b;
      border-radius: 10px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .card h2 { margin: 0 0 10px; font-size: 16px; color: #7dd3fc; }
    input, select {
      width: 100%;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid #2b4c7e;
      background: #0f223d;
      color: #f0f9ff;
      font-size: 14px;
      margin-bottom: 10px;
    }
    button {
      width: 100%;
      padding: 10px 14px;
      border: none;
      border-radius: 8px;
      background: #0284c7;
      color: #fff;
      font-weight: 600;
      font-size: 14px;
      cursor: pointer;
    }
    button:hover { background: #0369a1; }
    .output {
      margin-top: 18px;
      background: rgba(5, 13, 26, 0.92);
      border: 1px solid #2b4c7e;
      border-radius: 10px;
      padding: 14px;
      white-space: pre-line;
      font-family: Consolas, monospace;
      font-size: 14px;
      color: #bae6fd;
    }
  </style>
</head>
<body>
  <canvas id="snow-canvas"></canvas>
  <div class="box">
    <h1>AI Terminal</h1>
    <p class="sub">Разработчик: Эмирхан</p>

    <div class="ny-panel">
      <div class="ny-header">
        <span class="ny-title" id="ny-title">🎄 До Нового 2027 года (Бишкек)</span>
        <span class="ny-badge" id="ny-year-pct">Загрузка...</span>
      </div>
      <div class="ny-timer">
        <div class="ny-unit">
          <span class="ny-num" id="ny-days">00</span>
          <span class="ny-label">Дней</span>
        </div>
        <div class="ny-unit">
          <span class="ny-num" id="ny-hours">00</span>
          <span class="ny-label">Часов</span>
        </div>
        <div class="ny-unit">
          <span class="ny-num" id="ny-mins">00</span>
          <span class="ny-label">Минут</span>
        </div>
        <div class="ny-unit sec">
          <span class="ny-num" id="ny-secs">00</span>
          <span class="ny-label">Секунд</span>
        </div>
      </div>
      <div class="ny-progress-wrap">
        <div class="ny-progress-info">
          <span>Прогресс 2026 года</span>
          <span id="ny-pct-text">0%</span>
        </div>
        <div class="ny-bar">
          <div class="ny-bar-fill" id="ny-bar-fill"></div>
        </div>
      </div>
    </div>

    <div class="grid">
      <form class="card" method="POST">
        <div>
          <h2>Математика</h2>
          <input type="text" name="expr" value="{{ expr }}" placeholder="Например: 2+2*5" />
        </div>
        <button type="submit" name="action" value="math">Посчитать</button>
      </form>

      <form class="card" method="POST">
        <div>
          <h2>Погода и радар</h2>
          <input type="text" name="city" value="{{ city }}" placeholder="Город, например: Bishkek" />
        </div>
        <button type="submit" name="action" value="weather">Узнать</button>
      </form>

      <form class="card" method="POST">
        <div>
          <h2>Валюта → KGS</h2>
          <input type="text" name="amount" value="{{ amount }}" placeholder="Сумма, например: 100" />
          <select name="currency">
            <option value="USD" {% if currency == "USD" %}selected{% endif %}>USD (Доллар)</option>
            <option value="CNY" {% if currency == "CNY" %}selected{% endif %}>CNY (Юань)</option>
          </select>
        </div>
        <button type="submit" name="action" value="currency">Перевести</button>
      </form>
    </div>

    {% if result %}
      <div class="output">{{ result }}</div>
    {% endif %}
  </div>

  <script>
    // Таймер до Нового года по Бишкеку (UTC+6)
    const start2026 = Date.UTC(2025, 11, 31, 18, 0, 0); // 2026-01-01 00:00:00 +06:00
    const target2027 = Date.UTC(2026, 11, 31, 18, 0, 0); // 2027-01-01 00:00:00 +06:00

    function pad(n) {
      return String(n).padStart(2, "0");
    }

    function updateNewYearTimer() {
      const now = Date.now();
      const diff = target2027 - now;

      if (diff <= 0) {
        document.getElementById("ny-title").textContent = "🎆 С Новым 2027 годом!";
        document.getElementById("ny-days").textContent = "00";
        document.getElementById("ny-hours").textContent = "00";
        document.getElementById("ny-mins").textContent = "00";
        document.getElementById("ny-secs").textContent = "00";
        document.getElementById("ny-year-pct").textContent = "100% — Праздник!";
        document.getElementById("ny-pct-text").textContent = "100.00%";
        document.getElementById("ny-bar-fill").style.width = "100%";
        return;
      }

      const days = Math.floor(diff / (1000 * 60 * 60 * 24));
      const hours = Math.floor((diff / (1000 * 60 * 60)) % 24);
      const mins = Math.floor((diff / 1000 / 60) % 60);
      const secs = Math.floor((diff / 1000) % 60);

      document.getElementById("ny-days").textContent = pad(days);
      document.getElementById("ny-hours").textContent = pad(hours);
      document.getElementById("ny-mins").textContent = pad(mins);
      document.getElementById("ny-secs").textContent = pad(secs);

      const totalYear = target2027 - start2026;
      const passed = Math.max(0, Math.min(totalYear, now - start2026));
      const pct = (passed / totalYear) * 100;

      document.getElementById("ny-year-pct").textContent = `Осталось ${days} дн.`;
      document.getElementById("ny-pct-text").textContent = `${pct.toFixed(4)}%`;
      document.getElementById("ny-bar-fill").style.width = `${pct.toFixed(2)}%`;
    }

    updateNewYearTimer();
    setInterval(updateNewYearTimer, 1000);

    // Анимация снега
    const canvas = document.getElementById("snow-canvas");
    const ctx = canvas.getContext("2d");
    let w = canvas.width = window.innerWidth;
    let h = canvas.height = window.innerHeight;

    window.addEventListener("resize", () => {
      w = canvas.width = window.innerWidth;
      h = canvas.height = window.innerHeight;
    });

    const flakes = Array.from({ length: 65 }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      r: Math.random() * 2.4 + 0.9,
      speed: Math.random() * 0.9 + 0.4,
      drift: Math.random() * 0.6 - 0.3
    }));

    function renderSnow() {
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = "rgba(224, 242, 254, 0.72)";
      ctx.beginPath();
      for (const f of flakes) {
        ctx.moveTo(f.x, f.y);
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
      }
      ctx.fill();

      for (const f of flakes) {
        f.y += f.speed;
        f.x += f.drift + Math.sin(f.y * 0.01) * 0.25;
        if (f.y > h + 6) {
          f.y = -6;
          f.x = Math.random() * w;
        }
        if (f.x > w + 6) f.x = -6;
        if (f.x < -6) f.x = w + 6;
      }
      requestAnimationFrame(renderSnow);
    }
    renderSnow();
  </script>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    expr = ""
    city = "Bishkek"
    amount = ""
    currency = "USD"

    if request.method == "POST":
        action = request.form.get("action")
        expr = request.form.get("expr", "")
        city = request.form.get("city", "Bishkek")
        amount = request.form.get("amount", "")
        currency = request.form.get("currency", "USD")

        if action == "math":
            result = solve_math(expr)
        elif action == "weather":
            weather_info = get_weather(city)
            radar_info = get_space_radar(city)
            result = f"{weather_info}\n\n{radar_info}"
        elif action == "currency":
            result = convert_currency(amount, currency)

    return render_template_string(
        HTML_TEMPLATE,
        result=result,
        expr=expr,
        city=city,
        amount=amount,
        currency=currency,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
