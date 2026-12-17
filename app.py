import datetime
import json
import os

from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

TARGET_MILES = 2026.0
GOAL_DATE = datetime.date(2026, 12, 31)
DEFAULT_MILES = 1908.1
DATA_FILE = os.environ.get("DATA_FILE", "/opt/webapp/data.json")


def load_miles():
    try:
        with open(DATA_FILE) as f:
            return float(json.load(f)["current_miles"])
    except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError):
        return DEFAULT_MILES


def save_miles(miles):
    with open(DATA_FILE, "w") as f:
        json.dump({"current_miles": miles}, f)


PAGE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Road to {{ target }} Miles</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 480px; margin: 2rem auto; padding: 0 1rem; }
    h1 { font-size: 1.5rem; }
    .row { display: flex; justify-content: space-between; padding: .4rem 0; border-bottom: 1px solid #ddd; }
    .bar { background: #ddd; border-radius: 8px; height: 18px; margin: 1rem 0; overflow: hidden; }
    .bar div { background: #2e9e5b; height: 100%; width: {{ percent }}%; }
    form { margin-top: 2rem; display: flex; gap: .5rem; flex-wrap: wrap; }
    input, select, button { font-size: 1rem; padding: .5rem; }
    input[type=number] { flex: 1; min-width: 100px; }
  </style>
</head>
<body>
  <h1>🚴 Road to {{ target }} Miles</h1>
  <div class="bar"><div></div></div>

  <div class="row"><span>Today</span><span>{{ today }}</span></div>
  <div class="row"><span>Current progress</span><span>{{ "{:,.1f}".format(current) }} mi</span></div>
  <div class="row"><span>Miles remaining</span><span>{{ "{:,.1f}".format(remaining) }} mi</span></div>
  <div class="row"><span>Days left</span><span>{{ days_left }}</span></div>
  <div class="row"><span>Progress</span><span>{{ "{:.1f}".format(percent) }}%</span></div>

  {% if remaining > 0 %}
    <div class="row"><span>Needed daily</span><span>{{ "{:.2f}".format(daily) }} mi</span></div>
    <div class="row"><span>Needed weekly</span><span>{{ "{:.2f}".format(daily * 7) }} mi</span></div>
  {% else %}
    <p>🎉 Congratulations! You've smashed your goal! 🎉</p>
  {% endif %}

  <form method="post" action="{{ url_for('update') }}">
    <select name="mode">
      <option value="add">Add ride</option>
      <option value="set">Set total</option>
    </select>
    <input type="number" name="miles" step="0.1" min="0" required placeholder="miles">
    <button type="submit">Update</button>
  </form>
</body>
</html>
"""


@app.route("/")
def index():
    current = load_miles()
    today = datetime.date.today()
    remaining = max(0.0, TARGET_MILES - current)
    days_left = max(1, (GOAL_DATE - today).days + 1)  # includes today
    return render_template_string(
        PAGE,
        target=int(TARGET_MILES),
        today=today.strftime("%B %d, %Y"),
        current=current,
        remaining=remaining,
        days_left=days_left,
        percent=min(100.0, current / TARGET_MILES * 100),
        daily=remaining / days_left,
    )


@app.route("/update", methods=["POST"])
def update():
    try:
        miles = float(request.form["miles"])
    except (KeyError, ValueError):
        return redirect(url_for("index"))

    if request.form.get("mode") == "add":
        miles = load_miles() + miles
    save_miles(round(max(0.0, miles), 1))
    return redirect(url_for("index"))
