from flask import Flask, render_template_string, request, send_file

import engine

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Покедекс покемонов — подбор и поиск</title>
  <style>
    body { font-family: sans-serif; max-width: 720px; margin: 24px auto; padding: 0 12px; }
    h1 { font-size: 1.2rem; }
    section { margin-bottom: 28px; border-bottom: 1px solid #ccc; padding-bottom: 16px; }
    table { border-collapse: collapse; width: 100%; font-size: 0.9rem; }
    th, td { border: 1px solid #aaa; padding: 6px 8px; text-align: left; }
    th { background: #eee; }
    input[type="text"] { width: 100%; max-width: 400px; }
    button { margin-top: 6px; }
    .msg { color: #080; }
    .err { color: #800; }
    .hint { font-size: 0.9rem; color: #444; margin: 0 0 10px 0; }
  </style>
</head>
<body>
  <h1>Практическая работа №9 - Создание простой нейросети (имитация)</h1>

  <section id="sec-recommend">
    <h2>Какого покемона подобрать</h2>
    <p class="hint">Типы в запросе (любое слово из группы): огонь, огненный, fire; вода, водный, water; трава, травяной, grass; электричество, электрический, electric; псих, психический, psychic; дракон, dragon.</p>
    <p class="hint">Роли: сильный, strong, мощный; быстрый, fast, скоростной; живучий, tank, выносливый; умный, smart, интеллектуальный. Нажмите «Подобрать покемона».</p>
    <form method="post" action="{{ url_for('do_recommend') }}">
      <input name="query" placeholder="например: smart psychic, сильный огонь у покемона" value="{{ q or '' }}">
      <button type="submit">Подобрать покемона</button>
    </form>
    {% if rec_error %}<p class="err">{{ rec_error }}</p>{% endif %}
    {% if rec_warn %}<p class="err">{{ rec_warn }}</p>{% endif %}
    {% if rec %}
    <table>
      <tr><th>#</th><th>Имя покемона</th><th>Типы</th><th>Статы покемона</th><th>Очки</th><th>% от лидера</th></tr>
      {% for p in rec %}
      <tr>
        <td>{{ loop.index }}</td>
        <td>{{ p.name }}</td>
        <td>{{ p.type1 }} {{ p.type2 }}</td>
        <td>HP{{ p.hp }} A{{ p.attack }} D{{ p.defense }} SA{{ p.sp_attack }} SD{{ p.sp_defense }} Sp{{ p.speed }}</td>
        <td>{{ '%.1f'|format(p.score) }}</td>
        <td>{{ '%.1f'|format(p.percent) }}%</td>
      </tr>
      {% endfor %}
    </table>
    {% endif %}
  </section>

  <section id="sec-name">
    <h2>Поиск покемона по имени</h2>
    <p class="hint">Фрагмент имени покемона латиницей, затем «Найти покемона».</p>
    <form method="post" action="{{ url_for('do_name') }}">
      <input name="name_frag" placeholder="имя покемона, напр. pika" value="{{ nf or '' }}">
      <button type="submit">Найти покемона</button>
    </form>
    {% if name_rows is not none %}
      {% if name_rows|length == 0 %}
        <p class="err">Покемонов с таким именем не найдено</p>
      {% else %}
        <table>
          <tr><th>Имя покемона</th><th>Тип</th><th>Атака</th><th>Скорость</th></tr>
          {% for r in name_rows[:20] %}
          <tr><td>{{ r.name }}</td><td>{{ r.type1 }}</td><td>{{ r.attack }}</td><td>{{ r.speed }}</td></tr>
          {% endfor %}
        </table>
      {% endif %}
    {% endif %}
  </section>

  <section id="sec-weak">
    <h2>Самые слабые покемоны</h2>
    <p class="hint">Пять покемонов с минимальной суммой HP, атаки, защиты, спец.атаки, спец.защиты и скорости.</p>
    <p><a href="{{ url_for('do_weak') }}#sec-weak">Показать покемонов</a></p>
    {% if weak %}
    <table>
      <tr><th>Имя покемона</th><th>Сумма статов покемона</th><th>Тип</th></tr>
      {% for w in weak %}
      <tr><td>{{ w.name }}</td><td>{{ w.total }}</td><td>{{ w.type1 }} {{ w.type2 }}</td></tr>
      {% endfor %}
    </table>
    {% endif %}
  </section>

  <section id="sec-range">
    <h2>Фильтр покемонов по характеристике</h2>
    <p class="hint">Характеристика покемона и два числа — минимум и максимум включительно.</p>
    <form method="post" action="{{ url_for('do_range') }}">
      <p>Стат покемона: attack, defense, hp, speed, sp_attack, sp_defense (или атака, защита, скорость)</p>
      <input name="stat" placeholder="attack" value="{{ rs or '' }}">
      <input name="vmin" placeholder="мин" value="{{ rvmin or '' }}">
      <input name="vmax" placeholder="макс" value="{{ rvmax or '' }}">
      <button type="submit">Фильтр покемонов</button>
    </form>
    {% if range_err %}<p class="err">{{ range_err }}</p>{% endif %}
    {% if range_rows is not none %}
      {% if range_rows|length == 0 %}
        <p>Нет покемонов в этом диапазоне</p>
      {% else %}
    <table><tr><th>Имя покемона</th><th>Значение у покемона</th></tr>
      {% for r in range_rows[:25] %}
      <tr><td>{{ r.name }}</td><td>{{ r.val }}</td></tr>
      {% endfor %}
    </table>
      {% endif %}
    {% endif %}
  </section>

  <section id="sec-review">
    <h2>Отзыв о покемоне</h2>
    <p class="hint">Имя покемона как в датасете и текст — сохранится в reviews.json.</p>
    <form method="post" action="{{ url_for('do_review') }}">
      <input name="pname" placeholder="имя покемона (pikachu)" value="{{ rv_name or '' }}">
      <input name="rtext" placeholder="текст отзыва о покемоне" value="{{ rv_text or '' }}">
      <button type="submit">Сохранить отзыв о покемоне</button>
    </form>
    {% if review_msg %}<p class="msg">{{ review_msg }}</p>{% endif %}
  </section>

  <section id="sec-export">
    <h2>Скачать сводку по покемонам</h2>
    <p class="hint">CSV по каждому покемону и числу отзывов о покемоне.</p>
    <p><a href="{{ url_for('download_stats') }}">Скачать CSV покемонов</a></p>
  </section>
  {% if scroll_to %}
  <script>
    window.addEventListener("DOMContentLoaded", function () {
      var el = document.getElementById({{ scroll_to|tojson }});
      if (el) el.scrollIntoView({ block: "start", behavior: "auto" });
    });
  </script>
  {% endif %}
</body>
</html>
"""


def _page(**overrides):
    ctx = {
        "rec": None,
        "rec_error": None,
        "q": "",
        "name_rows": None,
        "nf": "",
        "weak": None,
        "range_rows": None,
        "range_err": None,
        "rs": "",
        "rvmin": "",
        "rvmax": "",
        "review_msg": None,
        "rv_name": "",
        "rv_text": "",
        "rec_warn": None,
        "scroll_to": None,
    }
    ctx.update(overrides)
    return render_template_string(PAGE, **ctx)


@app.route("/")
def index():
    return _page()


@app.post("/recommend")
def do_recommend():
    q = (request.form.get("query") or "").strip()
    if q:
        warn = (
            "Запрос о покемоне слишком короткий или без ключевых слов — порядок покемонов в топе почти случайный."
            if engine.is_vague_recommendation_query(q)
            else None
        )
        return _page(rec=engine.recommend(q, 5), q=q, rec_warn=warn, scroll_to="sec-recommend")
    return _page(rec_error="Введите запрос о покемоне", q=q, scroll_to="sec-recommend")


@app.post("/name")
def do_name():
    nf = (request.form.get("name_frag") or "").strip()
    df = engine.search_by_name(nf)
    rows = [r for _, r in df.iterrows()] if not df.empty else []
    return _page(name_rows=rows, nf=nf, scroll_to="sec-name")


@app.get("/weak")
def do_weak():
    return _page(weak=engine.top_weak(5), scroll_to="sec-weak")


@app.post("/range")
def do_range():
    rs = (request.form.get("stat") or "").strip()
    stat = engine.resolve_stat_key(rs) or (rs.lower() if rs.lower() in engine.NUM_STATS else None)
    rvmin = request.form.get("vmin") or ""
    rvmax = request.form.get("vmax") or ""
    if not stat:
        return _page(range_err="Неизвестный стат покемона", rs=rs, rvmin=rvmin, rvmax=rvmax, scroll_to="sec-range")
    try:
        lo = float(rvmin.replace(",", "."))
        hi = float(rvmax.replace(",", "."))
        if lo > hi:
            lo, hi = hi, lo
        df = engine.filter_by_stat_range(stat, lo, hi)
        range_rows = [{"name": r["name"], "val": int(r[stat])} for _, r in df.iterrows()]
    except ValueError:
        return _page(range_err="Нужны два числа для отбора покемонов", rs=rs, rvmin=rvmin, rvmax=rvmax, scroll_to="sec-range")
    return _page(
        range_rows=range_rows, rs=rs, rvmin=rvmin, rvmax=rvmax, range_err=None, scroll_to="sec-range"
    )


@app.post("/review")
def do_review():
    pname = (request.form.get("pname") or "").strip()
    rtext = (request.form.get("rtext") or "").strip()
    if not rtext:
        msg = "Пустой отзыв о покемоне"
    elif engine.add_review(pname, rtext):
        msg = "Сохранено: отзыв о покемоне"
    else:
        msg = "Покемон с таким именем не найден"
    return _page(review_msg=msg, rv_name=pname, rv_text=rtext, scroll_to="sec-review")


@app.get("/export.csv")
def download_stats():
    path = engine.export_stats_csv()
    return send_file(path, as_attachment=True, download_name="pokemon_stats_export.csv")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
