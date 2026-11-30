from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime
from difflib import SequenceMatcher
from functools import wraps

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template_string,
    request,
    session,
    url_for,
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "library_prototype.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "concept-a-plus-demo-key")


CSS = """
:root{--ink:#13213c;--navy:#101a38;--purple:#7657d5;--cyan:#34cbd5;--mint:#71e6bf;--pink:#d77ee7;--light:#f5f7ff;--green:#197a55;--amber:#9a5b00;--red:#b4234b;--grey:#667085;--border:rgba(104,112,160,.20)}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Inter,"Segoe UI",Arial,sans-serif;color:var(--ink);min-height:100vh;background:radial-gradient(circle at 8% 8%,rgba(113,230,191,.24),transparent 26%),radial-gradient(circle at 92% 12%,rgba(215,126,231,.22),transparent 28%),radial-gradient(circle at 48% 88%,rgba(52,203,213,.16),transparent 31%),#f7f8ff;background-attachment:fixed}
nav{position:sticky;top:0;z-index:20;color:white;padding:14px 5%;display:flex;justify-content:space-between;align-items:center;gap:22px;background:rgba(16,26,56,.88);backdrop-filter:blur(18px);border-bottom:1px solid rgba(255,255,255,.14);box-shadow:0 10px 30px rgba(30,35,75,.15)}
nav a{color:#edf5ff;text-decoration:none;margin-left:8px;padding:9px 12px;border-radius:10px;font-size:14px;transition:.2s}nav a:hover{background:rgba(255,255,255,.12)}.brand{font-weight:800;font-size:20px;letter-spacing:.2px}.brand span{background:linear-gradient(90deg,var(--mint),#9be7ff,var(--pink));-webkit-background-clip:text;color:transparent}
.role-pill{display:inline-flex;align-items:center;gap:7px;padding:7px 11px;border:1px solid rgba(255,255,255,.25);border-radius:999px;font-size:12px;color:#dffef4}.container{width:min(1120px,92%);margin:34px auto}
.hero{position:relative;overflow:hidden;background:linear-gradient(130deg,#101a38 0%,#36327d 55%,#176b78 100%);color:white;padding:58px;border-radius:26px;box-shadow:0 28px 60px rgba(41,38,100,.22);isolation:isolate}.hero:before,.hero:after{content:"";position:absolute;border-radius:50%;filter:blur(8px);opacity:.68;animation:auroraFloat 8s ease-in-out infinite alternate}.hero:before{width:340px;height:340px;background:radial-gradient(circle,var(--mint),transparent 68%);right:-90px;top:-130px}.hero:after{width:300px;height:300px;background:radial-gradient(circle,var(--pink),transparent 70%);right:160px;bottom:-220px;animation-delay:-3s}.hero>*{position:relative;z-index:1}.hero h1{margin:0 0 13px;font-size:clamp(32px,5vw,52px);max-width:720px;line-height:1.08}.hero p{max-width:700px;line-height:1.7;color:#e7eaff}.hero-layout{display:grid;grid-template-columns:1.35fr .65fr;gap:28px;align-items:center}.hero-art{min-height:260px;position:relative}.hero-art svg{width:100%;height:auto;filter:drop-shadow(0 24px 25px rgba(3,9,36,.25));animation:bookFloat 5s ease-in-out infinite}.orbit{position:absolute;border:1px solid rgba(255,255,255,.23);border-radius:50%;animation:spin 18s linear infinite}.orbit.one{width:220px;height:220px;right:10px;top:15px}.orbit.two{width:155px;height:155px;right:42px;top:47px;animation-direction:reverse;animation-duration:13s}.spark{position:absolute;width:9px;height:9px;border-radius:50%;background:#a6ffe3;box-shadow:0 0 18px #a6ffe3;animation:pulse 2.4s ease-in-out infinite}.spark.s1{right:45px;top:28px}.spark.s2{right:225px;top:150px;animation-delay:-1s}.spark.s3{right:85px;bottom:12px;animation-delay:-.5s}@keyframes auroraFloat{to{transform:translate(-45px,35px) scale(1.15)}}@keyframes bookFloat{50%{transform:translateY(-10px) rotate(1deg)}}@keyframes spin{to{transform:rotate(360deg)}}@keyframes pulse{50%{transform:scale(1.9);opacity:.35}}.eyebrow{text-transform:uppercase;letter-spacing:2px;font-weight:800;color:#96f6db;font-size:12px;margin-bottom:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px;margin:24px 0}.card{background:rgba(255,255,255,.84);backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.9);border-radius:18px;padding:22px;box-shadow:0 13px 34px rgba(48,49,94,.09);transition:transform .2s,box-shadow .2s}.card:hover{transform:translateY(-2px);box-shadow:0 18px 38px rgba(48,49,94,.13)}.card h3{margin-top:0}.feature-icon{width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(135deg,rgba(113,230,191,.3),rgba(118,87,213,.22));font-size:23px;margin-bottom:15px}
.btn{display:inline-block;background:linear-gradient(120deg,#6654d9,#327fd1);color:white;border:0;border-radius:11px;padding:12px 17px;text-decoration:none;cursor:pointer;font-weight:700;box-shadow:0 8px 18px rgba(83,83,194,.22);transition:.2s}.btn:hover{transform:translateY(-1px);filter:brightness(1.05)}.btn.secondary{background:rgba(255,255,255,.94);color:#4d4ab2;border:1px solid rgba(101,88,199,.35);box-shadow:none}.btn.danger{background:var(--red)}
form{background:rgba(255,255,255,.88);backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.9);border-radius:18px;padding:24px;box-shadow:0 13px 34px rgba(48,49,94,.08)}.inline-form{display:flex;gap:10px;align-items:center;flex-wrap:wrap}input,select,textarea{width:100%;padding:12px 13px;border:1px solid #c9cce3;border-radius:10px;margin:7px 0 16px;font:inherit;background:rgba(255,255,255,.92);outline:none}input:focus,select:focus,textarea:focus{border-color:var(--purple);box-shadow:0 0 0 4px rgba(118,87,213,.10)}.inline-form input{flex:1;min-width:240px;margin:0}.inline-form button{margin:0}label{font-weight:700}
table{width:100%;border-collapse:collapse;background:rgba(255,255,255,.9);border-radius:16px;overflow:hidden;box-shadow:0 12px 30px rgba(48,49,94,.07)}th,td{padding:13px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}th{background:linear-gradient(90deg,#ecebff,#e9fbf7);color:#303359}
.status{display:inline-block;padding:6px 10px;border-radius:999px;font-size:12px;font-weight:800;background:#eef2f6;color:#344054}.available,.resolved,.closed{background:#e7f9f0;color:var(--green)}.borrowed,.unavailable{background:#fdebf1;color:var(--red)}.under-verification,.under-review,.correction-required{background:#fff2dc;color:var(--amber)}.verified{background:#e9ebff;color:#4f46a5}
.notice{padding:14px 16px;border-radius:12px;margin:16px 0;background:rgba(255,247,224,.88);border:1px solid rgba(230,166,49,.25);border-left:4px solid #e5a62e}.success{background:#eaf8ee;border-left-color:var(--green)}.flash{padding:13px 15px;background:#ebeaff;border:1px solid #d8d5ff;border-radius:11px;margin:12px 0}.muted{color:var(--grey)}.two-col{display:grid;grid-template-columns:2fr 1fr;gap:20px}.actions{display:flex;gap:10px;flex-wrap:wrap}.metric{font-size:34px;font-weight:800;background:linear-gradient(100deg,#5f54ce,#168e9e);-webkit-background-clip:text;color:transparent}.map{background:linear-gradient(135deg,rgba(113,230,191,.17),rgba(118,87,213,.13));border:1px dashed #8f8bd1;border-radius:14px;padding:24px;text-align:center}
.guidance-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}.guide-panel{background:rgba(255,255,255,.86);border-radius:22px;padding:24px;border:1px solid rgba(255,255,255,.92);box-shadow:0 15px 36px rgba(48,49,94,.10)}.guide-illustration{height:155px;border-radius:18px;margin-bottom:20px;display:grid;place-items:center;overflow:hidden;background:linear-gradient(135deg,#dffbf2,#e5e0ff)}.guide-illustration.return{background:linear-gradient(135deg,#e1f7ff,#f6ddff)}.guide-illustration svg{width:90%;height:145px}.guide-head{display:flex;align-items:center;gap:13px;margin-bottom:18px}.guide-head .big-icon{width:54px;height:54px;border-radius:17px;display:grid;place-items:center;font-size:27px;background:linear-gradient(135deg,#b9f5df,#d9d4ff)}.guide-head h2{margin:0}.steps{display:flex;flex-direction:column;gap:0}.step{display:grid;grid-template-columns:46px 1fr;gap:13px;position:relative;padding-bottom:18px}.step:not(:last-child):before{content:"";position:absolute;left:21px;top:39px;bottom:0;width:2px;background:linear-gradient(var(--cyan),rgba(118,87,213,.18))}.step-no{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;color:white;font-weight:800;background:linear-gradient(135deg,#34cbd5,#7657d5);box-shadow:0 8px 16px rgba(82,96,190,.2)}.step h3{margin:2px 0 5px;font-size:16px}.step p{margin:0;color:var(--grey);line-height:1.5}.staff-shell{background:linear-gradient(120deg,rgba(18,27,59,.98),rgba(52,45,112,.95));padding:20px;border-radius:20px;color:white;margin-bottom:22px}.staff-shell p{color:#dfe6ff}.section-head{display:flex;justify-content:space-between;gap:25px;align-items:flex-end;margin:28px 0 15px}.section-head h1,.section-head h2{margin:0}.mini-illustration{width:180px;height:110px}.suggestions{display:flex;gap:9px;flex-wrap:wrap;margin:14px 0 26px}.chip{display:inline-flex;align-items:center;gap:7px;padding:9px 12px;border-radius:999px;background:rgba(255,255,255,.82);border:1px solid rgba(96,83,190,.18);text-decoration:none;color:#4a478c;font-size:13px;font-weight:700}.chip:hover{background:#eeecff}.info-strip{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:24px 0}.info-box{padding:17px;border-radius:16px;background:rgba(255,255,255,.72);border:1px solid rgba(255,255,255,.9)}.info-box strong{display:block;margin-bottom:5px}.empty-layout{display:grid;grid-template-columns:1fr .72fr;gap:24px;align-items:center;padding:24px;border-radius:22px;background:rgba(255,255,255,.72);border:1px solid white;box-shadow:0 14px 35px rgba(48,49,94,.08)}.empty-art{display:grid;place-items:center;min-height:260px}.empty-art svg{width:min(350px,100%);height:auto}.journey{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:24px}.journey-card{padding:18px;border-radius:17px;background:linear-gradient(145deg,rgba(255,255,255,.9),rgba(236,243,255,.82));border:1px solid white}.journey-card .num{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;color:white;font-weight:800;background:linear-gradient(135deg,var(--cyan),var(--purple));margin-bottom:10px}
footer{text-align:center;color:#8489a3;padding:34px;font-size:13px}@media(max-width:860px){.hero-layout,.empty-layout{grid-template-columns:1fr}.hero-art{display:none}}@media(max-width:760px){.two-col,.guidance-grid{grid-template-columns:1fr}.hero{padding:34px 25px}.hero h1{font-size:32px}nav{align-items:flex-start;flex-direction:column}nav a{margin:0 5px 0 0;padding:7px}.role-pill{display:none}.container{margin-top:24px}.info-strip,.journey{grid-template-columns:1fr}.section-head{align-items:flex-start}.mini-illustration{display:none}}
"""


BASE = """
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title }} | Library A+</title><style>{{ css }}</style></head><body>
<nav><div class="brand">PU Library <span>A+</span></div><div>
{% if session.get('staff') %}<span class="role-pill">● Authorised Staff Area</span><a href="{{ url_for('staff_dashboard') }}">Dashboard</a><a href="{{ url_for('staff_logout') }}">Logout</a>
{% else %}<a href="{{ url_for('home') }}">Home</a><a href="{{ url_for('search') }}">Search</a><a href="{{ url_for('guidance') }}">Library Guide</a><a href="{{ url_for('track_case') }}">Track Case</a><a href="{{ url_for('staff_login') }}">Staff Access</a>{% endif %}
</div></nav><main class="container">
{% for message in get_flashed_messages() %}<div class="flash">{{ message }}</div>{% endfor %}
{{ body|safe }}</main><footer>PU Library A+ • A clearer journey from search to shelf</footer></body></html>
"""


def page(title: str, body_template: str, **context):
    body = render_template_string(body_template, **context)
    return render_template_string(BASE, title=title, body=body, css=CSS)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS books (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          book_id TEXT UNIQUE NOT NULL, title TEXT NOT NULL, author TEXT NOT NULL,
          status TEXT NOT NULL, call_number TEXT, zone TEXT, shelf TEXT,
          last_updated TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cases (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          case_id TEXT UNIQUE NOT NULL, book_id TEXT NOT NULL,
          problem_type TEXT NOT NULL, reported_location TEXT,
          description TEXT NOT NULL, status TEXT NOT NULL,
          verification_result TEXT, cause TEXT, correction_action TEXT,
          submitted_at TEXT NOT NULL, updated_at TEXT NOT NULL, closed_at TEXT
        );
        """
    )
    count = db.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    if count == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        books = [
            ("BK001", "Operations Management", "Jay Heizer", "Available", "658.5 HEI", "Business & Management", "Shelf B-03", now),
            ("BK002", "Supply Chain Management", "Sunil Chopra", "Borrowed", "658.7 CHO", "Business & Management", "Shelf B-05", now),
            ("BK003", "Introduction to Industrial Engineering", "Gavriel Salvendy", "Available", "620.001 SAL", "Engineering", "Shelf E-02", now),
            ("BK004", "Human Factors in Engineering and Design", "Mark Sanders", "Under Verification", "620.82 SAN", "Engineering", "Shelf E-06", now),
            ("BK005", "Database System Concepts", "Abraham Silberschatz", "Available", "005.74 SIL", "Computer Science", "Shelf C-04", now),
            ("BK006", "Research Methods for Business Students", "Mark Saunders", "Unavailable", "650.072 SAU", "Research Methods", "Shelf R-01", now),
            ("BK007", "Quality Management for Organizational Excellence", "David Goetsch", "Available", "658.562 GOE", "Business & Management", "Shelf B-08", now),
            ("BK008", "Information Systems Analysis and Design", "Alan Dennis", "Available", "004.21 DEN", "Computer Science", "Shelf C-02", now),
        ]
        db.executemany("INSERT INTO books(book_id,title,author,status,call_number,zone,shelf,last_updated) VALUES(?,?,?,?,?,?,?,?)", books)
    db.commit()
    db.close()


def status_class(value: str) -> str:
    return value.lower().replace(" ", "-")


app.jinja_env.globals["status_class"] = status_class


def staff_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("staff"):
            flash("Please log in as staff first.")
            return redirect(url_for("staff_login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def home():
    return page("Home", """
    <section class="hero"><div class="hero-layout"><div><div class="eyebrow">Concept A+ • Smart Library Experience</div><h1>Find the right book with clearer information</h1>
    <p>Search the catalogue, understand book availability and shelf location, follow clear library guidance, and report information mismatches through one connected journey.</p>
    <div class="actions"><a class="btn" href="{{ url_for('search') }}">Search Books</a><a class="btn secondary" href="{{ url_for('track_case') }}">Track a Case</a></div></div>
    <div class="hero-art"><div class="orbit one"></div><div class="orbit two"></div><i class="spark s1"></i><i class="spark s2"></i><i class="spark s3"></i>
    <svg viewBox="0 0 330 280" aria-label="Animated books and search illustration"><defs><linearGradient id="bookg" x1="0" x2="1"><stop stop-color="#71e6bf"/><stop offset="1" stop-color="#51aee7"/></linearGradient><linearGradient id="screen" x1="0" x2="1"><stop stop-color="#8e7cf0"/><stop offset="1" stop-color="#d77ee7"/></linearGradient></defs><ellipse cx="166" cy="246" rx="112" ry="20" fill="#09132e" opacity=".25"/><rect x="75" y="186" width="175" height="27" rx="8" fill="#f7b5e9"/><rect x="62" y="155" width="196" height="31" rx="8" fill="url(#bookg)"/><rect x="83" y="121" width="157" height="34" rx="8" fill="#f9dc7a"/><rect x="113" y="62" width="108" height="66" rx="12" fill="url(#screen)" stroke="#fff" stroke-width="4"/><circle cx="164" cy="94" r="16" fill="none" stroke="#fff" stroke-width="6"/><path d="m176 106 17 17" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path d="M102 155v31M224 155v31M116 186v27M235 186v27" stroke="#fff" opacity=".75" stroke-width="4"/></svg></div></div></section>
    <div class="section-head"><div><div class="eyebrow" style="color:#5d53c7">One Connected Experience</div><h2>Everything you need, from query to resolution</h2></div></div>
    <div class="grid"><div class="card"><div class="guide-illustration"><svg viewBox="0 0 220 130"><circle cx="82" cy="58" r="34" fill="#fff" stroke="#5f67d8" stroke-width="8"/><path d="m106 83 35 31" stroke="#5f67d8" stroke-width="12" stroke-linecap="round"/><rect x="122" y="24" width="76" height="13" rx="6" fill="#70dfc1"/><rect x="134" y="46" width="64" height="10" rx="5" fill="#b3a8f4"/><rect x="143" y="65" width="55" height="10" rx="5" fill="#f2a8df"/></svg></div><h3>Flexible Book Search</h3><p>Use titles, authors, keywords, call numbers, partial words, or approximate spelling.</p></div>
    <div class="card"><div class="guide-illustration return"><svg viewBox="0 0 220 130"><path d="M42 101h137V42H42z" fill="#fff" stroke="#635bd1" stroke-width="6"/><path d="M55 42V23h112v19" fill="#a8eee0" stroke="#635bd1" stroke-width="6"/><path d="M83 101V66h55v35" fill="#d8d2ff"/><path d="m159 67 25-25 15 15-25 25z" fill="#f1a7dd"/></svg></div><h3>Clear Shelf Journey</h3><p>Read the call number, zone, shelf, and simple route before walking to the collection.</p></div>
    <div class="card"><div class="guide-illustration"><svg viewBox="0 0 220 130"><rect x="53" y="20" width="115" height="90" rx="15" fill="#fff" stroke="#5f67d8" stroke-width="6"/><path d="M75 49h70M75 69h52M75 89h62" stroke="#6edfc0" stroke-width="9" stroke-linecap="round"/><circle cx="171" cy="91" r="27" fill="#d77ee7"/><path d="M171 77v18M171 104h.1" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg></div><h3>Structured Issue Report</h3><p>Choose a problem category, explain the observation, and receive a unique case ID.</p></div>
    <div class="card"><div class="guide-illustration return"><svg viewBox="0 0 220 130"><rect x="48" y="26" width="124" height="82" rx="14" fill="#fff" stroke="#5f67d8" stroke-width="6"/><circle cx="87" cy="61" r="18" fill="#70dfc1"/><path d="m78 61 7 7 14-17" fill="none" stroke="#fff" stroke-width="6"/><rect x="116" y="49" width="39" height="9" rx="4" fill="#aea5ef"/><rect x="73" y="88" width="82" height="8" rx="4" fill="#f0a5dc"/></svg></div><h3>Verified Resolution</h3><p>Authorised staff verify the report, document the cause, record action, and close the case.</p></div></div>
    """)


def search_score(query: str, book) -> float:
    q = query.lower().strip()
    fields = [book["title"].lower(), book["author"].lower(), book["book_id"].lower(), book["call_number"].lower()]
    if any(q in field for field in fields):
        return 1.0
    return max(SequenceMatcher(None, q, field).ratio() for field in fields)


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    books = []
    if query:
        rows = get_db().execute("SELECT * FROM books").fetchall()
        ranked = sorted(((search_score(query, b), b) for b in rows), key=lambda item: item[0], reverse=True)
        books = [b for score, b in ranked if score >= 0.34][:5]
    return page("Search", """
    <div class="section-head"><div><div class="eyebrow" style="color:#5d53c7">Explore the Collection</div><h1>Search the Catalogue</h1><p class="muted">Search by title, author, book ID, call number, or approximate spelling.</p></div>
    <svg class="mini-illustration" viewBox="0 0 200 120"><rect x="18" y="26" width="119" height="75" rx="14" fill="#fff" stroke="#665bd1" stroke-width="5"/><circle cx="74" cy="61" r="20" fill="none" stroke="#37c6d1" stroke-width="8"/><path d="m88 76 25 22" stroke="#37c6d1" stroke-width="9" stroke-linecap="round"/><rect x="130" y="18" width="53" height="18" rx="8" fill="#71e6bf"/><rect x="142" y="45" width="41" height="15" rx="7" fill="#d77ee7"/><rect x="148" y="69" width="35" height="15" rx="7" fill="#f1cf6b"/></svg></div>
    <form class="inline-form" method="get"><input name="q" value="{{ query }}" placeholder="Try: Operations, Alan Dennis, 658.5, or a mistyped title" aria-label="Book search"><button class="btn">Search</button></form>
    <div class="suggestions"><span class="muted" style="padding:9px 0">Quick searches:</span><a class="chip" href="?q=management">Management</a><a class="chip" href="?q=engineering">Engineering</a><a class="chip" href="?q=information">Information Systems</a><a class="chip" href="?q=quality">Quality</a><a class="chip" href="?q=research">Research Methods</a></div>
    {% if query %}<p class="muted">Showing <strong>{{ books|length }}</strong> closest {% if books|length == 1 %}result{% else %}results{% endif %} for <strong>{{ query }}</strong>.</p>
      {% if books %}<div class="grid">{% for b in books %}<article class="card"><span class="status {{ status_class(b.status) }}">{{ b.status }}</span>
      <h3>{{ b.title }}</h3><p>{{ b.author }}</p><p><strong>Call number:</strong> {{ b.call_number }}<br><strong>Location:</strong> {{ b.zone }} • {{ b.shelf }}</p>
      <a class="btn" href="{{ url_for('book_detail', book_id=b.book_id) }}">View Details</a></article>{% endfor %}</div>
      {% else %}<div class="notice">No close result was found. Try a shorter title, author name, or different keyword.</div>{% endif %}
    {% else %}<div class="empty-layout"><div><h2>Start with anything you remember</h2><p class="muted">You do not need to know the complete title. The search also compares author names, book IDs, call numbers, partial titles, and similar spelling.</p>
    <div class="info-strip"><div class="info-box"><strong>Approximate spelling</strong><span class="muted">Try “operatons managment”</span></div><div class="info-box"><strong>Author search</strong><span class="muted">Try “Alan Dennis”</span></div><div class="info-box"><strong>Call number</strong><span class="muted">Try “658.5”</span></div></div></div>
    <div class="empty-art"><svg viewBox="0 0 360 280"><defs><linearGradient id="desk" x1="0" x2="1"><stop stop-color="#6edfc0"/><stop offset="1" stop-color="#56a9e6"/></linearGradient></defs><ellipse cx="181" cy="247" rx="133" ry="20" fill="#8d8ac3" opacity=".18"/><rect x="48" y="189" width="266" height="24" rx="10" fill="url(#desk)"/><rect x="74" y="213" width="14" height="42" rx="6" fill="#5b57ab"/><rect x="275" y="213" width="14" height="42" rx="6" fill="#5b57ab"/><rect x="112" y="67" width="143" height="105" rx="17" fill="#fff" stroke="#665bd1" stroke-width="7"/><circle cx="172" cy="112" r="26" fill="none" stroke="#35c4d0" stroke-width="10"/><path d="m191 132 31 29" stroke="#35c4d0" stroke-width="12" stroke-linecap="round"/><rect x="267" y="90" width="52" height="18" rx="8" fill="#d77ee7"/><rect x="273" y="118" width="46" height="18" rx="8" fill="#71e6bf"/><rect x="280" y="146" width="39" height="18" rx="8" fill="#f1cf6b"/></svg></div></div>{% endif %}
    """, query=query, books=books)


@app.route("/book/<book_id>")
def book_detail(book_id):
    book = get_db().execute("SELECT * FROM books WHERE book_id=?", (book_id,)).fetchone()
    if not book:
        return page("Not Found", "<h1>Book not found</h1>"), 404
    return page(book["title"], """
    <div class="two-col"><section><h1>{{ book.title }}</h1><p class="muted">{{ book.author }} • {{ book.book_id }}</p>
    <div class="card"><h2>Book Information</h2><p><span class="status {{ status_class(book.status) }}">{{ book.status }}</span></p>
    <p><strong>Call number:</strong> {{ book.call_number }}<br><strong>Zone:</strong> {{ book.zone }}<br><strong>Shelf:</strong> {{ book.shelf }}<br><strong>Sample record updated:</strong> {{ book.last_updated }}</p></div>
    <div class="card"><h2>Call-number guidance</h2><p>The first number identifies the subject group. Use the letters to confirm the author code, then follow the shelf labels in numerical order.</p>
    <div class="map"><strong>Entrance → {{ book.zone }} → {{ book.shelf }}</strong><br><span class="muted">Illustrative shelf guidance only</span></div></div></section>
    <aside><div class="card"><h3>Next actions</h3><div class="actions"><a class="btn" href="{{ url_for('report_issue', book_id=book.book_id) }}">Report Mismatch</a><a class="btn secondary" href="{{ url_for('guidance') }}">Borrow/Return Guide</a></div></div>
    <div class="notice">A displayed status is a sample prototype record and does not confirm live shelf availability.</div></aside></div>
    """, book=book)


@app.route("/guidance")
def guidance():
    return page("Borrowing and Returning Guidance", """
    <div class="eyebrow" style="color:#5d53c7">Your Library Journey</div><h1>Borrowing and Returning Guidance</h1><p class="muted">Clear steps help students confirm each transaction and reduce incomplete borrowing or returning records.</p>
    <div class="guidance-grid">
    <section class="guide-panel"><div class="guide-illustration"><svg viewBox="0 0 320 150"><rect x="29" y="92" width="254" height="22" rx="9" fill="#5d58b7"/><rect x="53" y="55" width="60" height="37" rx="7" fill="#f3b4e2"/><rect x="118" y="43" width="72" height="49" rx="7" fill="#73dfc1"/><rect x="195" y="61" width="62" height="31" rx="7" fill="#f2d06d"/><circle cx="265" cy="45" r="25" fill="#fff" stroke="#37c6d1" stroke-width="7"/><path d="m282 62 20 19" stroke="#37c6d1" stroke-width="9" stroke-linecap="round"/><path d="M62 114v22M250 114v22" stroke="#5d58b7" stroke-width="9" stroke-linecap="round"/></svg></div><div class="guide-head"><div class="big-icon">↗</div><div><h2>Borrow a Book</h2><span class="muted">Student journey</span></div></div><div class="steps">
    <div class="step"><div class="step-no">1</div><div><h3>Search the catalogue</h3><p>Enter a title, author, keyword, or approximate spelling.</p></div></div>
    <div class="step"><div class="step-no">2</div><div><h3>Check recorded availability</h3><p>Read the written status before going to the shelf.</p></div></div>
    <div class="step"><div class="step-no">3</div><div><h3>Follow the location guide</h3><p>Use the call number, zone, and shelf shown on the book page.</p></div></div>
    <div class="step"><div class="step-no">4</div><div><h3>Visit the circulation desk</h3><p>Bring the physical book to authorised library staff.</p></div></div>
    <div class="step"><div class="step-no">5</div><div><h3>Confirm the transaction</h3><p>Check that the borrowing record and due date are correct.</p></div></div></div></section>
    <section class="guide-panel"><div class="guide-illustration return"><svg viewBox="0 0 320 150"><rect x="53" y="30" width="214" height="93" rx="14" fill="#fff" stroke="#665bd1" stroke-width="6"/><rect x="81" y="55" width="73" height="48" rx="8" fill="#dcd6ff"/><path d="M91 55V43h53v12" stroke="#665bd1" stroke-width="7"/><circle cx="211" cy="74" r="29" fill="#71e6bf"/><path d="m196 75 11 11 21-27" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><path d="M72 123v14M248 123v14" stroke="#665bd1" stroke-width="9" stroke-linecap="round"/></svg></div><div class="guide-head"><div class="big-icon">↙</div><div><h2>Return a Book</h2><span class="muted">Student and staff journey</span></div></div><div class="steps">
    <div class="step"><div class="step-no">1</div><div><h3>Bring the book to the desk</h3><p>Returns are processed through the circulation desk.</p></div></div>
    <div class="step"><div class="step-no">2</div><div><h3>Staff inspect the book</h3><p>Authorised staff check the returned item and its record.</p></div></div>
    <div class="step"><div class="step-no">3</div><div><h3>Record the return</h3><p>The staff member completes the return transaction.</p></div></div>
    <div class="step"><div class="step-no">4</div><div><h3>Confirm processing</h3><p>Ensure the return is recorded before the book is reshelved.</p></div></div>
    <div class="step"><div class="step-no">5</div><div><h3>Report an incorrect status</h3><p>If the status remains incorrect, submit a traceable mismatch report.</p></div></div></div></section></div>
    <div class="notice">Staff interview information indicates a seven-day loan period with possible extension. Final rules must be confirmed by the library before implementation.</div>
    """)


@app.route("/report/<book_id>", methods=["GET", "POST"])
def report_issue(book_id):
    db = get_db()
    book = db.execute("SELECT * FROM books WHERE book_id=?", (book_id,)).fetchone()
    if not book:
        return page("Not Found", "<h1>Book not found</h1>"), 404
    if request.method == "POST":
        problem = request.form.get("problem_type", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("reported_location", "").strip()
        if not problem or not description:
            flash("Problem type and description are required.")
        else:
            case_id = "CASE-" + datetime.now().strftime("%y%m%d") + "-" + uuid.uuid4().hex[:5].upper()
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            db.execute("INSERT INTO cases(case_id,book_id,problem_type,reported_location,description,status,submitted_at,updated_at) VALUES(?,?,?,?,?,?,?,?)",
                       (case_id, book_id, problem, location, description, "Submitted", now, now))
            db.commit()
            return redirect(url_for("report_success", case_id=case_id))
    return page("Report Mismatch", """
    <h1>Report an Information Mismatch</h1><p><strong>{{ book.title }}</strong> ({{ book.book_id }})</p>
    <form method="post"><label>Problem category</label><select name="problem_type" required><option value="">Select a category</option>
    {% for option in options %}<option>{{ option }}</option>{% endfor %}</select>
    <label>Location you checked</label><input name="reported_location" placeholder="Example: Shelf B-03">
    <label>Short description</label><textarea name="description" rows="5" required placeholder="Explain what you observed. Do not enter personal information."></textarea>
    <button class="btn">Submit Report</button></form>
    """, book=book, options=["Book not found at indicated shelf", "Book found on another shelf", "Displayed status appears incorrect", "Call number is unclear", "Shelf or zone information appears incorrect", "Returned book is still displayed as borrowed", "Other information problem"])


@app.route("/report-success/<case_id>")
def report_success(case_id):
    return page("Report Submitted", """
    <div class="card"><h1>Report Submitted</h1><p>Your case ID is:</p><p class="metric">{{ case_id }}</p>
    <p>Save this ID to track the case. Library staff must verify the report before any correction is recorded.</p>
    <a class="btn" href="{{ url_for('track_case', case_id=case_id) }}">Track This Case</a></div>
    """, case_id=case_id)


@app.route("/track")
def track_case():
    case_id = request.args.get("case_id", "").strip().upper()
    case = None
    if case_id:
        case = get_db().execute("SELECT c.*, b.title FROM cases c JOIN books b ON b.book_id=c.book_id WHERE c.case_id=?", (case_id,)).fetchone()
    return page("Track Case", """
    <div class="section-head"><div><div class="eyebrow" style="color:#5d53c7">From Report to Resolution</div><h1>Track a Report</h1><p class="muted">Enter the unique case ID received after submitting a mismatch report.</p></div>
    <svg class="mini-illustration" viewBox="0 0 200 120"><path d="M28 83c28-49 53 13 78-29s46-8 66-30" fill="none" stroke="#6e62d9" stroke-width="7" stroke-linecap="round"/><circle cx="29" cy="83" r="11" fill="#71e6bf"/><circle cx="106" cy="54" r="11" fill="#37c6d1"/><circle cx="172" cy="24" r="11" fill="#d77ee7"/><path d="m163 25 6 6 12-15" fill="none" stroke="#fff" stroke-width="4"/></svg></div>
    <form class="inline-form"><input name="case_id" value="{{ case_id }}" placeholder="Example: CASE-261130-ABCDE"><button class="btn">Track Case</button></form>
    {% if case_id and not case %}<div class="notice">No case was found with that ID.</div>{% endif %}
    {% if case %}<div class="card"><h2>{{ case.case_id }}</h2><p><span class="status {{ status_class(case.status) }}">{{ case.status }}</span></p>
    <p><strong>Book:</strong> {{ case.title }} ({{ case.book_id }})<br><strong>Problem:</strong> {{ case.problem_type }}<br><strong>Submitted:</strong> {{ case.submitted_at }}<br><strong>Last updated:</strong> {{ case.updated_at }}</p>
    {% if case.verification_result %}<p><strong>Verification:</strong> {{ case.verification_result }}</p>{% endif %}
    {% if case.correction_action %}<p><strong>Action:</strong> {{ case.correction_action }}</p>{% endif %}</div>
    {% else %}{% if not case_id %}<div class="empty-layout" style="margin-top:24px"><div><h2>One case ID, complete visibility</h2><p class="muted">After you report a missing book or incorrect information, the system creates a unique ID. Use it here to see the latest staff action.</p>
    <div class="journey"><div class="journey-card"><div class="num">1</div><strong>Submit</strong><p class="muted">Report the observed mismatch.</p></div><div class="journey-card"><div class="num">2</div><strong>Verify</strong><p class="muted">Authorised staff review the case.</p></div><div class="journey-card"><div class="num">3</div><strong>Resolve</strong><p class="muted">Track action until closure.</p></div></div></div>
    <div class="empty-art"><svg viewBox="0 0 360 280"><ellipse cx="180" cy="245" rx="125" ry="19" fill="#8d8ac3" opacity=".18"/><rect x="90" y="45" width="179" height="171" rx="21" fill="#fff" stroke="#665bd1" stroke-width="7"/><rect x="119" y="77" width="91" height="13" rx="6" fill="#71e6bf"/><rect x="119" y="103" width="119" height="11" rx="5" fill="#d4cff7"/><rect x="119" y="126" width="101" height="11" rx="5" fill="#d4cff7"/><circle cx="243" cy="177" r="43" fill="#37c6d1"/><path d="m223 177 14 14 28-35" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/><path d="M60 111c-19 20-20 59 7 75" fill="none" stroke="#d77ee7" stroke-width="8" stroke-linecap="round"/><path d="m56 181 14 7-2-17" fill="#d77ee7"/></svg></div></div>{% endif %}{% endif %}
    """, case_id=case_id, case=case)


@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        if request.form.get("password") == "staff123":
            session["staff"] = True
            return redirect(url_for("staff_dashboard"))
        flash("Incorrect demo password.")
    return page("Staff Login", """
    <div class="staff-shell"><div class="eyebrow">Restricted Workspace</div><h1>Library Staff Access</h1><p>This area is only for verification, correction recording, case-status control, and mismatch monitoring.</p></div><form method="post"><label>Demo password</label><input type="password" name="password" required><button class="btn">Enter Staff Workspace</button></form>
    <div class="notice">For classroom demonstration only. Password: <strong>staff123</strong></div>
    """)


@app.route("/staff/logout")
def staff_logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/staff")
@staff_required
def staff_dashboard():
    db = get_db()
    cases = db.execute("SELECT c.*, b.title FROM cases c JOIN books b ON b.book_id=c.book_id ORDER BY c.id DESC").fetchall()
    statuses = ["Submitted", "Under Review", "Verified", "Correction Required", "Resolved", "Closed", "Not Confirmed"]
    counts = {s: db.execute("SELECT COUNT(*) FROM cases WHERE status=?", (s,)).fetchone()[0] for s in statuses}
    return page("Staff Dashboard", """
    <div class="staff-shell"><div class="eyebrow">Authorised Staff Only</div><h1>Verification & Correction Dashboard</h1><p>Review student reports, verify the reported condition, record the cause and corrective action, then resolve or close the case.</p></div><div class="grid">{% for label in ['Submitted','Under Review','Verified','Resolved','Closed'] %}<div class="card"><div class="metric">{{ counts[label] }}</div><div>{{ label }}</div></div>{% endfor %}</div>
    <h2>Reported Cases</h2>{% if cases %}<table><thead><tr><th>Case</th><th>Book</th><th>Problem</th><th>Status</th><th>Updated</th><th></th></tr></thead><tbody>
    {% for c in cases %}<tr><td>{{ c.case_id }}</td><td>{{ c.title }}</td><td>{{ c.problem_type }}</td><td><span class="status {{ status_class(c.status) }}">{{ c.status }}</span></td><td>{{ c.updated_at }}</td><td><a href="{{ url_for('staff_case', case_id=c.case_id) }}">Open</a></td></tr>{% endfor %}</tbody></table>
    {% else %}<div class="notice">No reports have been submitted yet.</div>{% endif %}
    """, cases=cases, counts=counts)


@app.route("/staff/case/<case_id>", methods=["GET", "POST"])
@staff_required
def staff_case(case_id):
    db = get_db()
    case = db.execute("SELECT c.*, b.title, b.status AS book_status, b.shelf, b.zone FROM cases c JOIN books b ON b.book_id=c.book_id WHERE c.case_id=?", (case_id,)).fetchone()
    if not case:
        return page("Not Found", "<h1>Case not found</h1>"), 404
    if request.method == "POST":
        status = request.form.get("status")
        verification = request.form.get("verification_result", "").strip()
        cause = request.form.get("cause", "").strip()
        correction = request.form.get("correction_action", "").strip()
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        closed_at = now if status in ("Closed", "Not Confirmed") else None
        db.execute("UPDATE cases SET status=?, verification_result=?, cause=?, correction_action=?, updated_at=?, closed_at=? WHERE case_id=?",
                   (status, verification, cause, correction, now, closed_at, case_id))
        db.commit()
        flash("Case updated successfully.")
        return redirect(url_for("staff_case", case_id=case_id))
    return page("Case Detail", """
    <h1>{{ case.case_id }}</h1><div class="two-col"><section class="card"><h2>Reported Information</h2>
    <p><strong>Book:</strong> {{ case.title }} ({{ case.book_id }})<br><strong>Sample status:</strong> {{ case.book_status }}<br><strong>Expected location:</strong> {{ case.zone }} • {{ case.shelf }}</p>
    <p><strong>Problem:</strong> {{ case.problem_type }}<br><strong>Reported location:</strong> {{ case.reported_location or 'Not provided' }}<br><strong>Description:</strong> {{ case.description }}</p>
    <p class="muted">Submitted {{ case.submitted_at }}</p></section>
    <section><form method="post"><label>Case status</label><select name="status">{% for s in statuses %}<option {% if s==case.status %}selected{% endif %}>{{ s }}</option>{% endfor %}</select>
    <label>Verification result</label><textarea name="verification_result" rows="3">{{ case.verification_result or '' }}</textarea>
    <label>Identified cause</label><select name="cause"><option value="">Select cause</option>{% for c in causes %}<option {% if c==case.cause %}selected{% endif %}>{{ c }}</option>{% endfor %}</select>
    <label>Correction or follow-up action</label><textarea name="correction_action" rows="4">{{ case.correction_action or '' }}</textarea><button class="btn">Save Update</button></form></section></div>
    """, case=case, statuses=["Submitted", "Under Review", "Verified", "Correction Required", "Resolved", "Closed", "Not Confirmed"], causes=["Misplaced book", "Unprocessed borrowing transaction", "Unprocessed return transaction", "Incorrect shelf information", "Incomplete catalogue information", "Possible system issue", "Report not confirmed", "Other"])


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
