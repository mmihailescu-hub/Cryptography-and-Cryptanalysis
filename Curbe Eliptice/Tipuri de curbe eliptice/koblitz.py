# app_koblitz.py
from flask import Flask, request, render_template_string
import io
import base64
import numpy as np
import matplotlib
matplotlib.use("Agg")  # backend fara interfata grafica
import matplotlib.pyplot as plt

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ro">
<head>
    <meta charset="UTF-8">
    <title>Curba Koblitz - y² + x·y = x³ + a·x² + b</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background: #f4f4f4;
        }
        header {
            background: #2c3e50;
            color: #ecf0f1;
            padding: 15px 25px;
        }
        header h1 {
            margin: 0;
            font-size: 24px;
        }
        main {
            margin: 20px auto;
            max-width: 980px;
            background: #ffffff;
            padding: 20px 25px 30px 25px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border-radius: 8px;
        }
        .form-row {
            margin-bottom: 10px;
        }
        label {
            display: inline-block;
            width: 120px;
        }
        input[type="text"] {
            padding: 5px 8px;
            width: 140px;
        }
        .buttons {
            margin-top: 10px;
        }
        button {
            padding: 7px 15px;
            margin-right: 10px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            background: #3498db;
            color: #fff;
            font-size: 14px;
        }
        button.demo {
            background: #27ae60;
        }
        button:hover {
            opacity: 0.9;
        }
        .error {
            color: #c0392b;
            margin-top: 10px;
        }
        .result-info {
            margin-top: 15px;
            font-size: 14px;
        }
        .plot-container {
            margin-top: 20px;
            text-align: center;
        }
        .author {
            margin-top: 30px;
            padding-top: 15px;
            border-top: 1px solid #ddd;
            font-size: 14px;
            color: #555;
        }
        code {
            background: #f0f0f0;
            padding: 2px 4px;
            border-radius: 3px;
        }
        h2, h3 {
            margin-top: 25px;
        }
        table {
            border-collapse: collapse;
            margin-top: 10px;
            width: 100%;
        }
        table, th, td {
            border: 1px solid #ddd;
        }
        th, td {
            padding: 6px 8px;
            text-align: center;
        }
        th {
            background: #f7f7f7;
        }
        .math-steps {
            font-size: 14px;
            line-height: 1.5;
        }
    </style>
</head>
<body>
<header>
    <h1>Curba Koblitz (forma extinsa): y² + x·y = x³ + a·x² + b</h1>
</header>

<main>
    <p>
        Aceasta pagina calculeaza si reprezinta grafic o <strong>curba de tip Koblitz</strong> intr-o forma generala:
    </p>
    <p style="text-align:center; font-weight:bold;">
        y² + x·y = x³ + a·x² + b
    </p>
    <p>
        In mod clasic, curbele Koblitz au b = 1 si a in multimea {0, 1}, peste un corp de caracteristica 2.
        Aici folosim o forma reala extinsa, in care <code>a</code> si <code>b</code> pot fi introduse de la tastatura,
        pentru a intelege forma grafica a curbei.
    </p>

    <form method="POST">
        <div class="form-row">
            <label for="a">Coeficient a:</label>
            <input type="text" id="a" name="a" value="{{ a }}">
        </div>
        <div class="form-row">
            <label for="b">Coeficient b:</label>
            <input type="text" id="b" name="b" value="{{ b }}">
        </div>
        <div class="buttons">
            <button type="submit" name="action" value="calc">Calculeaza</button>
            <button type="submit" name="action" value="demo" class="demo">Demo</button>
        </div>
    </form>

    {% if error %}
    <div class="error">{{ error }}</div>
    {% endif %}

    {% if a is not none and a != "" and b is not none and b != "" %}
    <div class="result-info">
        <p><strong>Coeficienti utilizati:</strong> a = {{ a }}, b = {{ b }}</p>
        <p>
            In forma clasica, curbele Koblitz au de obicei b = 1 si a egal cu 0 sau 1.
            In aplicatia aceasta, tratam a si b ca numere reale pentru a putea desena curba in planul real.
        </p>
    </div>
    {% endif %}

    {% if plot_data %}
    <div class="plot-container">
        <img src="data:image/png;base64,{{ plot_data }}" alt="Grafic curba Koblitz">
    </div>
    {% endif %}

    {% if steps and steps|length > 0 %}
    <h2>Calcul matematic pas cu pas</h2>
    <div class="math-steps">
        <p><strong>1. Ecuatia generala</strong></p>
        <p>
            Pornim de la ecuatia de tip Koblitz in forma extinsa:
        </p>
        <p style="text-align:center;">
            y² + x·y = x³ + a·x² + b
        </p>

        <p><strong>2. Inlocuirea coeficientilor a si b</strong></p>
        <p>
            Pentru valorile a = {{ a }} si b = {{ b }}, ecuatia devine:
        </p>
        <p style="text-align:center;">
            y² + x·y = x³ + {{ a }}·x² + {{ b }}
        </p>

        <p><strong>3. Privim ecuatia ca o ecuatie de gradul al doilea in y</strong></p>
        <p>
            Rescriem ecuatia astfel:
        </p>
        <p style="text-align:center;">
            y² + x·y − (x³ + a·x² + b) = 0
        </p>
        <p>
            Pentru un x fix, aceasta este o ecuatie de forma:
        </p>
        <p style="text-align:center;">
            y² + x·y + c(x) = 0, unde c(x) = −(x³ + a·x² + b)
        </p>
        <p>
            Discriminantul acestei ecuatii in raport cu variabila y este:
        </p>
        <p style="text-align:center;">
            D(x) = x² − 4·c(x) = x² + 4·(x³ + a·x² + b)
        </p>
        <p>
            Daca D(x) este mai mare sau egal cu 0, atunci exista doua solutii reale:
        </p>
        <p style="text-align:center;">
            y₁(x) = (−x + √D(x)) / 2<br>
            y₂(x) = (−x − √D(x)) / 2
        </p>

        <h3>4. Exemple de puncte calculate pentru cateva valori x</h3>
        <p>
            Alegem cateva valori simple pentru x (de exemplu: −2, −1, −0.5, 0, 0.5, 1, 2) si calculam:
        </p>
        <ul>
            <li>numarator(x) = x³ + a·x² + b</li>
            <li>D(x) = x² + 4·numarator(x)</li>
            <li>daca D(x) ≥ 0, calculam y₁(x) si y₂(x)</li>
        </ul>

        <table>
            <thead>
                <tr>
                    <th>x</th>
                    <th>numarator(x) = x³ + a·x² + b</th>
                    <th>D(x) = x² + 4·numarator(x)</th>
                    <th>Exista solutii reale?</th>
                    <th>y₁(x) = (−x + √D) / 2</th>
                    <th>y₂(x) = (−x − √D) / 2</th>
                </tr>
            </thead>
            <tbody>
                {% for s in steps %}
                <tr>
                    <td>{{ "%.3f"|format(s.x) }}</td>
                    <td>{{ "%.5f"|format(s.num) }}</td>
                    <td>{{ "%.5f"|format(s.disc) }}</td>
                    <td>
                        {% if s.valid %}
                            Da (D(x) ≥ 0)
                        {% else %}
                            Nu (D(x) < 0)
                        {% endif %}
                    </td>
                    <td>
                        {% if s.y1 is not none %}
                            {{ "%.5f"|format(s.y1) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                    <td>
                        {% if s.y2 is not none %}
                            {{ "%.5f"|format(s.y2) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <h3>5. Cum desenam curba</h3>
        <p>
            Pentru a desena curba, alegem un interval pentru x, de exemplu de la −2 la 2,
            impartit in multe puncte (de exemplu 1000 de valori). Pentru fiecare valoare x calculam:
        </p>
        <p style="text-align:center;">
            numarator(x) = x³ + a·x² + b<br>
            D(x) = x² + 4·numarator(x)
        </p>
        <p>
            Pasii sunt:
        </p>
        <ul>
            <li>Selectam doar valorile pentru care D(x) este mai mare sau egal cu 0 (altfel nu avem solutii reale).</li>
            <li>Pentru acele valori x, calculam y₁(x) si y₂(x) folosind formulele de mai sus.</li>
            <li>Reprezentam grafic punctele (x, y₁(x)) si (x, y₂(x)) pentru a obtine curba Koblitz in planul real.</li>
        </ul>
    </div>
    {% endif %}

    <div class="author">
        <strong>Informatii despre autor</strong><br>
        Autor:      Marius Iulian Mihailescu, Dr.<br>
        Afiliere:   Master <i>Securitatea Sistemelor Informatice si a Comunicatiilor</i>, Facultatea de Inginerie si Informatica, Universitatea <i>Spiru Haret</i><br>
        E-mail:     m.mihailescu.mi@spiruharet.ro<br>        
        Proiect demonstrativ: Curbe de tip Koblitz<br>
        Pentru:     Disciplina Criptografie si Criptanaliza        
    </div>
</main>
</body>
</html>
"""


def genereaza_grafic(a: float, b: float) -> str:
    """
    Genereaza imaginea curbei Koblitz extinse:
    y^2 + x*y = x^3 + a*x^2 + b
    ca PNG base64.
    """
    x = np.linspace(-2, 2, 1000)
    num = x**3 + a * x**2 + b
    disc = x**2 + 4 * num  # D(x)

    # pastram doar punctele unde D(x) >= 0
    mask_real = disc >= 0
    x_valid = x[mask_real]
    disc_valid = disc[mask_real]

    if x_valid.size == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Nu exista puncte reale\nin intervalul ales.",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    else:
        sqrt_disc = np.sqrt(disc_valid)
        y1 = (-x_valid + sqrt_disc) / 2.0
        y2 = (-x_valid - sqrt_disc) / 2.0

        fig, ax = plt.subplots()
        ax.plot(x_valid, y1)
        ax.plot(x_valid, y2)

        ax.axhline(0, linewidth=0.8)
        ax.axvline(0, linewidth=0.8)
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(f"Curba Koblitz extinsa: y² + x·y = x³ + ({a})·x² + ({b})")
        ax.grid(True)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("ascii")
    return img_base64


def calc_puncte_demo(a: float, b: float, xs=None, max_points: int = 7):
    """
    Calculeaza cateva puncte discrete pentru curba
    y² + x·y = x³ + a·x² + b, pentru explicatia "pas cu pas".
    """
    if xs is None:
        xs = [-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0]

    steps = []
    for x in xs[:max_points]:
        x_val = float(x)
        num = x_val**3 + a * x_val**2 + b
        disc = x_val**2 + 4 * num
        if disc >= 0:
            sqrt_disc = float(np.sqrt(disc))
            y1 = (-x_val + sqrt_disc) / 2.0
            y2 = (-x_val - sqrt_disc) / 2.0
            valid = True
        else:
            y1 = None
            y2 = None
            valid = False

        step = type(
            "Step",
            (object,),
            {
                "x": x_val,
                "num": float(num),
                "disc": float(disc),
                "valid": valid,
                "y1": y1,
                "y2": y2,
            },
        )
        steps.append(step)
    return steps


@app.route("/", methods=["GET", "POST"])
def index():
    a = None
    b = None
    a_float = None
    b_float = None
    plot_data = None
    error = None
    steps = None

    # Valori demo (aproape de o curba Koblitz clasica: a = 1, b = 1)
    DEMO_A = 1.0
    DEMO_B = 1.0

    if request.method == "POST":
        action = request.form.get("action")
        if action == "demo":
            a_float = DEMO_A
            b_float = DEMO_B
            a = str(DEMO_A)
            b = str(DEMO_B)
        else:
            try:
                a_str = request.form.get("a", "1").replace(",", ".")
                b_str = request.form.get("b", "1").replace(",", ".")
                a_float = float(a_str)
                b_float = float(b_str)
                a = a_str
                b = b_str
            except ValueError:
                error = "Introduceti valori numerice valide pentru a si b (exemplu: 1, 0, -1.5)."
                a_str = request.form.get("a", "")
                b_str = request.form.get("b", "")
                return render_template_string(
                    HTML_TEMPLATE,
                    a=a_str,
                    b=b_str,
                    plot_data=None,
                    error=error,
                    steps=None,
                )

        plot_data = genereaza_grafic(a_float, b_float)
        steps = calc_puncte_demo(a_float, b_float)

    a_display = "" if a is None else a
    b_display = "" if b is None else b

    return render_template_string(
        HTML_TEMPLATE,
        a=a_display,
        b=b_display,
        plot_data=plot_data,
        error=error,
        steps=steps,
    )


if __name__ == "__main__":
    app.run(debug=True)
