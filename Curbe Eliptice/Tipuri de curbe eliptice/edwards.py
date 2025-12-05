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
    <title>Curba Edwards - x² + y² = 1 + d·x²·y²</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background: #f4f4f4;
        }
        header {
            background: #34495e;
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
    <h1>Curba Edwards: x² + y² = 1 + d·x²·y²</h1>
</header>

<main>
    <p>
        Aceasta pagina calculeaza si reprezinta grafic o <strong>curba Edwards</strong> in forma:
    </p>
    <p style="text-align:center; font-weight:bold;">
        x² + y² = 1 + d·x²·y²
    </p>
    <p>
        Coeficientul <code>d</code> poate fi introdus de la tastatura.
        Aplicatia afiseaza graficul curbei si o explicatie a calculului matematic pas cu pas,
        folosind doar text obisnuit (fara notatii de tip LaTeX).
    </p>

    <form method="POST">
        <div class="form-row">
            <label for="d">d:</label>
            <input type="text" id="d" name="d" value="{{ d }}">
        </div>
        <div class="buttons">
            <button type="submit" name="action" value="calc">Calculeaza</button>
            <button type="submit" name="action" value="demo" class="demo">Demo</button>
        </div>
    </form>

    {% if error %}
    <div class="error">{{ error }}</div>
    {% endif %}

    {% if d is not none and d != "" %}
    <div class="result-info">
        <p><strong>Coeficient utilizat:</strong> d = {{ d }}</p>
        <p>
            in multe aplicatii, o curba Edwards este "bine comportata" (nesingulara) daca d este diferit de 0 si 1.
        </p>
        <p>
            in cazul nostru:
            {% if d_float == 0 %}
                d = 0 → obtinem cercul unitate x² + y² = 1.
            {% elif d_float == 1 %}
                d = 1 → curba devine degenerata (forma se schimba semnificativ).
            {% else %}
                d = {{ d }} → curba este, in general, nesingulara (in functie de campul pe care lucram).
            {% endif %}
        </p>
    </div>
    {% endif %}

    {% if plot_data %}
    <div class="plot-container">
        <img src="data:image/png;base64,{{ plot_data }}" alt="Grafic curba Edwards">
    </div>
    {% endif %}

    {% if steps and steps|length > 0 %}
    <h2>Calcul matematic pas cu pas</h2>
    <div class="math-steps">
        <p><strong>1. Ecuatia generala</strong></p>
        <p>
            Pornim de la ecuatia generala a curbei Edwards:
        </p>
        <p style="text-align:center;">
            x² + y² = 1 + d·x²·y²
        </p>

        <p><strong>2. inlocuirea coeficientului d</strong></p>
        <p>
            Pentru valoarea d = {{ d }}, ecuatia devine:
        </p>
        <p style="text-align:center;">
            x² + y² = 1 + {{ d }}·x²·y²
        </p>

        <p><strong>3. Exprimarea lui y² in functie de x</strong></p>
        <p>
            Mutam toti termenii cu y² in partea stanga:
        </p>
        <p style="text-align:center;">
            x² + y² = 1 + d·x²·y²<br>
            y² − d·x²·y² = 1 − x²<br>
            y²·(1 − d·x²) = 1 − x²
        </p>
        <p>
            Presupunem ca 1 − d·x² este diferit de 0, astfel incat putem imparti:
        </p>
        <p style="text-align:center;">
            y² = (1 − x²) / (1 − d·x²)
        </p>
        <p>
            Notam partea dreapta cu RHS(x), de la "Right-Hand Side" (partea dreapta a ecuatiei):
        </p>
        <p style="text-align:center;">
            RHS(x) = (1 − x²) / (1 − d·x²)
        </p>
        <p>
            Pentru ca y sa fie un numar real trebuie sa fie indeplinite doua conditii:
        </p>
        <ul>
            <li>1 − d·x² ≠ 0, altfel am imparti la zero;</li>
            <li>RHS(x) ≥ 0, altfel nu am avea radical real.</li>
        </ul>
        <p>
            Daca aceste conditii sunt indeplinite, atunci:
        </p>
        <p style="text-align:center;">
            y₁ = +√RHS(x) si y₂ = −√RHS(x)
        </p>

        <h3>4. Exemple de puncte calculate pentru cateva valori x</h3>
        <p>
            Alegem cateva valori simple pentru x (de exemplu: −0.8, −0.5, −0.2, 0, 0.2, 0.5, 0.8) si calculam
            pas cu pas expresiile:
        </p>

        <table>
            <thead>
                <tr>
                    <th>x</th>
                    <th>Numarator: 1 − x²</th>
                    <th>Numitor: 1 − d·x²</th>
                    <th>RHS(x) = (1 − x²) / (1 − d·x²)</th>
                    <th>Exista solutii reale?</th>
                    <th>y₁ = +√RHS(x)</th>
                    <th>y₂ = −√RHS(x)</th>
                </tr>
            </thead>
            <tbody>
                {% for s in steps %}
                <tr>
                    <td>{{ "%.3f"|format(s.x) }}</td>
                    <td>{{ "%.5f"|format(s.num) }}</td>
                    <td>{{ "%.5f"|format(s.den) }}</td>
                    <td>
                        {% if s.rhs is not none %}
                            {{ "%.5f"|format(s.rhs) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                    <td>
                        {% if s.valid %}
                            Da (RHS(x) ≥ 0 si numitor ≠ 0)
                        {% else %}
                            Nu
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

        <h3>5. Cum desenam curba</h3>
        <p>
            Pentru a desena curba, alegem un interval pentru x, de exemplu de la −1.5 la 1.5,
            impartit in foarte multe puncte (de exemplu 800 de valori).
            Pentru fiecare valoare x calculam:
        </p>
        <p style="text-align:center;">
            RHS(x) = (1 − x²) / (1 − d·x²)
        </p>
        <p>
            Pastram doar punctele pentru care:
        </p>
        <ul>
            <li>1 − d·x² este diferit de 0 (nu impartim la zero);</li>
            <li>RHS(x) este mai mare sau egal cu 0 (pentru ca radicalul sa fie real).</li>
        </ul>
        <p>
            Pentru aceste puncte, calculam y₁ = +√RHS(x) si y₂ = −√RHS(x) si reprezentam grafic
            toate punctele (x, y₁) si (x, y₂). Astfel obtinem desenul curbei Edwards
            pentru coeficientul d ales.
        </p>
    </div>
    {% endif %}

    <div class="author">
        <strong>Informatii despre autor</strong><br>
        Autor:      Marius Iulian Mihailescu, Dr.<br>
        Afiliere:   Master <i>Securitatea Sistemelor Informatice si a Comunicatiilor</i>, Facultatea de Inginerie si Informatica, Universitatea <i>Spiru Haret</i><br>
        E-mail:     m.mihailescu.mi@spiruharet.ro<br>        
        Proiect demonstrativ/educational: Curbe eliptice in forma Edwards<br>
        Pentru:     Disciplina Criptografie si Criptanaliza        
    </div>
</main>
</body>
</html>
"""


def genereaza_grafic(d: float) -> str:
    """
    Genereaza imaginea curbei Edwards x² + y² = 1 + d·x²·y² ca PNG base64.
    """
    x = np.linspace(-1.5, 1.5, 800)

    num = 1.0 - x**2         # 1 - x²
    den = 1.0 - d * x**2     # 1 - d·x²

    # Evitam impartirea la zero
    mask_den = np.abs(den) > 1e-9
    x_temp = x[mask_den]
    num_temp = num[mask_den]
    den_temp = den[mask_den]

    rhs = num_temp / den_temp

    # Pastram doar valorile pentru care RHS(x) ≥ 0 (solutii reale)
    mask_real = rhs >= 0
    x_valid = x_temp[mask_real]
    rhs_valid = rhs[mask_real]

    if x_valid.size == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Nu exista puncte reale\nin intervalul ales.",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    else:
        y = np.sqrt(rhs_valid)

        fig, ax = plt.subplots()
        # Ramura superioara
        ax.plot(x_valid, y)
        # Ramura inferioara
        ax.plot(x_valid, -y)

        ax.axhline(0, linewidth=0.8)
        ax.axvline(0, linewidth=0.8)
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(f"Curba Edwards: x² + y² = 1 + ({d})·x²·y²")
        ax.grid(True)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("ascii")
    return img_base64


def calc_puncte_demo(d: float, xs=None, max_points: int = 7):
    """
    Calculeaza cateva puncte discrete pentru curba
    x² + y² = 1 + d·x²·y², pentru explicatia "pas cu pas".
    """
    if xs is None:
        xs = [-0.8, -0.5, -0.2, 0.0, 0.2, 0.5, 0.8]

    steps = []
    for x in xs[:max_points]:
        x = float(x)
        num = 1.0 - x**2          # 1 - x²
        den = 1.0 - d * x**2      # 1 - d·x²

        if abs(den) < 1e-9:
            rhs = None
            valid = False
            y_plus = None
            y_minus = None
        else:
            rhs = num / den
            if rhs >= 0:
                valid = True
                y_plus = float(np.sqrt(rhs))
                y_minus = -y_plus
            else:
                valid = False
                y_plus = None
                y_minus = None

        steps.append(
            type("Step", (object,), {
                "x": x,
                "num": float(num),
                "den": float(den),
                "rhs": None if rhs is None else float(rhs),
                "valid": valid,
                "y_plus": y_plus,
                "y_minus": y_minus
            })
        )
    return steps


@app.route("/", methods=["GET", "POST"])
def index():
    d = None
    d_float = None
    plot_data = None
    error = None
    steps = None

    # Valoare demo pentru d (poti schimba dupa preferinte)
    DEMO_D = -0.5

    if request.method == "POST":
        action = request.form.get("action")
        if action == "demo":
            d_float = DEMO_D
            d = str(DEMO_D)
        else:
            try:
                d_str = request.form.get("d", "0").replace(",", ".")
                d_float = float(d_str)
                d = d_str
            except ValueError:
                error = "Introduceti o valoare numerica valida pentru d (exemplu: 0.5, -1, 1.25)."
                d_str = request.form.get("d", "")
                return render_template_string(
                    HTML_TEMPLATE,
                    d=d_str,
                    d_float=0.0,
                    plot_data=None,
                    error=error,
                    steps=None,
                )

        plot_data = genereaza_grafic(d_float)
        steps = calc_puncte_demo(d_float)

    d_display = "" if d is None else d

    return render_template_string(
        HTML_TEMPLATE,
        d=d_display,
        d_float=d_float if d_float is not None else 0.0,
        plot_data=plot_data,
        error=error,
        steps=steps,
    )


if __name__ == "__main__":
    app.run(debug=True)