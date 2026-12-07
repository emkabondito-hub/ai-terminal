from flask import Flask, render_template_string, request
from core import solve_math, get_weather

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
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
      background: #0d1117;
      color: #e6edf3;
      display: flex;
      justify-content: center;
      align-items: center;
      padding: 24px;
    }
    .box {
      width: 100%;
      max-width: 720px;
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 14px;
      padding: 24px;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    h1 { margin: 0 0 6px; font-size: 24px; }
    .sub { color: #8b949e; margin: 0 0 20px; font-size: 14px; }
    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }
    @media (max-width: 640px) {
      .grid { grid-template-columns: 1fr; }
    }
    .card {
      background: #0d1117;
      border: 1px solid #30363d;
      border-radius: 10px;
      padding: 16px;
    }
    .card h2 { margin: 0 0 10px; font-size: 16px; color: #58a6ff; }
    input {
      width: 100%;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid #30363d;
      background: #161b22;
      color: #e6edf3;
      font-size: 14px;
      margin-bottom: 10px;
    }
    button {
      width: 100%;
      padding: 10px 14px;
      border: none;
      border-radius: 8px;
      background: #238636;
      color: #fff;
      font-weight: 600;
      font-size: 14px;
      cursor: pointer;
    }
    button:hover { background: #2ea043; }
    .output {
      margin-top: 18px;
      background: #010409;
      border: 1px solid #30363d;
      border-radius: 10px;
      padding: 14px;
      white-space: pre-line;
      font-family: Consolas, monospace;
      font-size: 14px;
      color: #7ee787;
    }
  </style>
</head>
<body>
  <div class="box">
    <h1>AI Terminal v1.0</h1>
    <p class="sub">Веб-интерфейс поверх твоего ядра на Python (SymPy + wttr.in)</p>

    <div class="grid">
      <form class="card" method="POST">
        <h2>Математика и уравнения</h2>
        <input type="hidden" name="action" value="math" />
        <input type="text" name="expr" value="{{ expr }}" placeholder="2*x + 5 = 17 или (25*4 + 18)/2" required />
        <button type="submit">Посчитать</button>
      </form>

      <form class="card" method="POST">
        <h2>Погода в городе</h2>
        <input type="hidden" name="action" value="weather" />
        <input type="text" name="city" value="{{ city }}" placeholder="Например: Bishkek" required />
        <button type="submit">Узнать погоду</button>
      </form>
    </div>

    {% if result %}
      <div class="output">{{ result }}</div>
    {% endif %}
  </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    expr = ""
    city = "Bishkek"

    if request.method == "POST":
        action = request.form.get("action")
        if action == "math":
            expr = request.form.get("expr", "")
            result = solve_math(expr)
        elif action == "weather":
            city = request.form.get("city", "")
            result = get_weather(city)

    return render_template_string(HTML_TEMPLATE, result=result, expr=expr, city=city)

if __name__ == "__main__":
    app.run(debug=True)