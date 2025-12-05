# app.py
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
    <title>Curba Weierstrass - y² = x³ + ax + b</title>
    <script>
        // incarcam MathJax pentru afisare frumoasa a formulelor
        window.MathJax = {
            tex: {inlineMath: [['$', '$'], ['\\\\(', '\\\\)']]}
        };
    </script>
    <script id="MathJax-script" async
            src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
    </script>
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
            width: 100px;
        }
        input[type="text"] {
            padding: 5px 8px;
            width: 120px;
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
    <h1>Curba Weierstrass: y² = x³ + ax + b</h1>
</header>
<main>
    <p>
        Aceasta pagina calculeaza si reprezinta grafic curba eliptica in forma Weierstrass clasica
        <code>y² = x³ + ax + b</code>, pentru coeficientii <code>a</code> si <code>b</code> 
        introdusi de utilizator. Mai jos gasesti si <strong>calculul matematic pas cu pas</strong>.
    </p>

    <form method="POST">
        <div class="form-row">
            <label for="a">a:</label>
            <input type="text" id="a" name="a" value="{{ a }}">
        </div>
        <div class="form-row">
            <label for="b">b:</label>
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
            Discriminantul curbei:
            $$\\Delta = -16(4a^3 + 27b^2) = -16\\big(4\\cdot {{ a }}^3 + 27\\cdot {{ b }}^2\\big) = {{ discriminant }}$$
            {% if singular %}
                <br><span style="color:#c0392b;">Curba este singulara (nu este eliptica in sens strict).</span>
            {% else %}
                <br><span style="color:#27ae60;">Curba este nesingulara (eliptica).</span>
            {% endif %}
        </p>
    </div>
    {% endif %}

    {% if plot_data %}
    <div class="plot-container">
        <img src="data:image/png;base64,{{ plot_data }}" alt="Grafic curba Weierstrass">
    </div>
    {% endif %}

    {% if steps and steps|length > 0 %}
    <h2>Calcul matematic pas cu pas</h2>
    <div class="math-steps">
        <p>1. Pornim de la ecuatia generala a curbei Weierstrass:</p>
        <p style="text-align:center;">
            $$y^2 = x^3 + ax + b$$
        </p>

        <p>2. Pentru valorile introduse, $a = {{ a }}$ si $b = {{ b }}$, ecuatia devine:</p>
        <p style="text-align:center;">
            $$y^2 = x^3 + ({{ a }})x + ({{ b }})$$
        </p>

        <p>3. Alegem cateva valori pentru $x$ (in jurul originii, de exemplu $x \\in \\{-3,-2,-1,0,1,2,3\\}$)
           si calculam partea dreapta:
           $$\\text{RHS}(x) = x^3 + ax + b$$
           Daca $\\text{RHS}(x) \\ge 0$, atunci exista solutii reale
           $$y = \\pm \\sqrt{\\text{RHS}(x)}.$$
        </p>

        <h3>Exemple de puncte calculate</h3>
        <table>
            <thead>
                <tr>
                    <th>x</th>
                    <th>$x^3 + ax + b$ (RHS)</th>
                    <th>Exista solutii reale?</th>
                    <th>$y_1 = +\\sqrt{\\text{RHS}}$</th>
                    <th>$y_2 = -\\sqrt{\\text{RHS}}$</th>
                </tr>
            </thead>
            <tbody>
                {% for s in steps %}
                <tr>
                    <td>{{ "%.3f"|format(s.x) }}</td>
                    <td>{{ "%.5f"|format(s.rhs) }}</td>
                    <td>
                        {% if s.rhs >= 0 %}
                            Da (RHS ≥ 0)
                        {% else %}
                            Nu (RHS &lt; 0)
                        {% endif %}
                    </td>
                    <td>
                        {% if s.y_plus is not none %}
                            {{ "%.5f"|format(s.y_plus) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                    <td>
                        {% if s.y_minus is not none %}
                            {{ "%.5f"|format(s.y_minus) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <p>
            4. Pentru a desena curba, luam un interval mai fin pentru $x$ (de exemplu $x \\in [-5, 5]$ cu multi pasi),
            calculam $\\text{RHS}(x)$ pentru fiecare punct, pastram doar valorile cu $\\text{RHS}(x) \\ge 0$ si
            reprezentam grafic punctele $(x, +\\sqrt{\\text{RHS}})$ si $(x, -\\sqrt{\\text{RHS}})$.
        </p>
    </div>
    {% endif %}

    <div class="author">
        <strong>Informatii despre autor</strong><br>
        Autor:      Marius Iulian Mihailescu, Dr.<br>
        Afiliere:   Master <i>Securitatea Sistemelor Informatice si a Comunicatiilor</i>, Facultatea de Inginerie si Informatica, Universitatea <i>Spiru Haret</i><br>
        E-mail:     m.mihailescu.mi@spiruharet.ro<br>        
        Proiect demonstrativ/educational: Curbe eliptice in forma Weierstrass<br>
        Pentru:     Disciplina Criptografie si Criptanaliza
    </div>
</main>
</body>
</html>
"""


def genereaza_grafic(a: float, b: float):
    """
    Genereaza imaginea curbei y^2 = x^3 + a x + b ca PNG base64.
    Returneaza (data_uri_base64, discriminant, singular_bool).
    """
    x = np.linspace(-5, 5, 800)
    rhs = x**3 + a * x + b

    mask = rhs >= 0
    x_valid = x[mask]
    rhs_valid = rhs[mask]

    if x_valid.size == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Nu exista puncte reale\nin intervalul ales.",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    else:
        y = np.sqrt(rhs_valid)

        fig, ax = plt.subplots()
        ax.plot(x_valid, y)
        ax.plot(x_valid, -y)

        ax.axhline(0, linewidth=0.8)
        ax.axvline(0, linewidth=0.8)
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(f"Curba Weierstrass: y² = x³ + ({a})x + ({b})")
        ax.grid(True)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("ascii")

    discriminant = -16 * (4 * a**3 + 27 * b**2)
    singular = (discriminant == 0)

    return img_base64, discriminant, singular


def calc_puncte_demo(a: float, b: float, xs=None, max_points: int = 7):
    """
    Calculeaza cateva puncte discrete de pe curba y^2 = x^3 + ax + b
    pentru a fi afisate ca exemplu "pas cu pas".
    """
    if xs is None:
        xs = [-3, -2, -1, 0, 1, 2, 3]

    steps = []
    for x in xs[:max_points]:
        rhs = x**3 + a * x + b
        if rhs >= 0:
            y_plus = float(np.sqrt(rhs))
            y_minus = -y_plus
        else:
            y_plus = None
            y_minus = None

        steps.append(
            type("Step", (object,), {
                "x": float(x),
                "rhs": float(rhs),
                "y_plus": y_plus,
                "y_minus": y_minus
            })
        )
    return steps


@app.route("/", methods=["GET", "POST"])
def index():
    a = None
    b = None
    plot_data = None
    error = None
    discriminant = None
    singular = None
    steps = None

    DEMO_A = -1.0
    DEMO_B = 1.0

    if request.method == "POST":
        action = request.form.get("action")
        if action == "demo":
            a = DEMO_A
            b = DEMO_B
        else:
            try:
                a = float(request.form.get("a", "0").replace(",", "."))
                b = float(request.form.get("b", "0").replace(",", "."))
            except ValueError:
                error = "Introduceti valori numerice valide pentru a si b (ex: 1, -2.5)."
                a_str = request.form.get("a", "")
                b_str = request.form.get("b", "")
                return render_template_string(
                    HTML_TEMPLATE,
                    a=a_str,
                    b=b_str,
                    plot_data=None,
                    error=error,
                    discriminant=None,
                    singular=None,
                    steps=None,
                )

        plot_data, discriminant, singular = genereaza_grafic(a, b)
        steps = calc_puncte_demo(a, b)

    a_display = "" if a is None else str(a)
    b_display = "" if b is None else str(b)

    return render_template_string(
        HTML_TEMPLATE,
        a=a_display if a is not None else "",
        b=b_display if b is not None else "",
        plot_data=plot_data,
        error=error,
        discriminant=discriminant,
        singular=singular,
        steps=steps,
    )


if __name__ == "__main__":
    app.run(debug=True)
