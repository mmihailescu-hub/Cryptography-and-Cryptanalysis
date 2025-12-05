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
    <title>Curba Montgomery - B·y² = x³ + A·x² + x</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background: #f4f4f4;
        }
        header {
            background: #8e44ad;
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
    <h1>Curba Montgomery: B·y² = x³ + A·x² + x</h1>
</header>

<main>
    <p>
        Aceasta pagina calculeaza si reprezinta grafic o <strong>curba Montgomery</strong> in forma:
    </p>
    <p style="text-align:center; font-weight:bold;">
        B·y² = x³ + A·x² + x
    </p>
    <p>
        Coeficientii <code>A</code> si <code>B</code> pot fi introdusi de la tastatura.
        Aplicatia afiseaza graficul curbei si o explicatie a calculului matematic pas cu pas,
        folosind doar text obisnuit (fara notatii LaTeX).
    </p>

    <form method="POST">
        <div class="form-row">
            <label for="A">A:</label>
            <input type="text" id="A" name="A" value="{{ A }}">
        </div>
        <div class="form-row">
            <label for="B">B:</label>
            <input type="text" id="B" name="B" value="{{ B }}">
        </div>
        <div class="buttons">
            <button type="submit" name="action" value="calc">Calculeaza</button>
            <button type="submit" name="action" value="demo" class="demo">Demo</button>
        </div>
    </form>

    {% if error %}
    <div class="error">{{ error }}</div>
    {% endif %}

    {% if A is not none and A != "" and B is not none and B != "" %}
    <div class="result-info">
        <p><strong>Coeficienti utilizati:</strong> A = {{ A }}, B = {{ B }}</p>
        <p>
            in forma Montgomery, curba este in general nesingulara (intr-un corp cu caracteristica diferita de 2 si 3)
            daca B este diferit de 0 si A² este diferit de 4.
        </p>
        <p>
            Pentru valorile introduse:
        </p>
        <ul>
            <li>B = {{ B }}{% if B_zero %} → B este 0, ecuatia nu mai are forma standard Montgomery.{% else %} → B este diferit de 0.{% endif %}</li>
            <li>A² − 4 = {{ A2_minus_4 }}{% if A2_minus_4_zero %} → A² este egal cu 4 (curba devine singulara).{% else %} → A² este diferit de 4 (conditie favorabila pentru nesingularitate).{% endif %}</li>
        </ul>
    </div>
    {% endif %}

    {% if plot_data %}
    <div class="plot-container">
        <img src="data:image/png;base64,{{ plot_data }}" alt="Grafic curba Montgomery">
    </div>
    {% endif %}

    {% if steps and steps|length > 0 %}
    <h2>Calcul matematic pas cu pas</h2>
    <div class="math-steps">
        <p><strong>1. Ecuatia generala</strong></p>
        <p>
            Pornim de la ecuatia generala a curbei Montgomery:
        </p>
        <p style="text-align:center;">
            B·y² = x³ + A·x² + x
        </p>

        <p><strong>2. inlocuirea coeficientilor</strong></p>
        <p>
            Pentru valorile A = {{ A }} si B = {{ B }}, ecuatia devine:
        </p>
        <p style="text-align:center;">
            {{ B }}·y² = x³ + {{ A }}·x² + x
        </p>

        <p><strong>3. Exprimarea lui y in functie de x</strong></p>
        <p>
            Presupunem ca B este diferit de 0, astfel incat putem imparti ambii membri ai ecuatiei la B.
            Obtinem:
        </p>
        <p style="text-align:center;">
            y² = (x³ + A·x² + x) / B
        </p>
        <p>
            Notam:
        </p>
        <p style="text-align:center;">
            RHS(x) = (x³ + A·x² + x) / B
        </p>
        <p>
            RHS vine de la "Right-Hand Side", adica "partea dreapta a ecuatiei".
            Pentru ca y sa fie un numar real trebuie ca RHS(x) sa fie mai mare sau egal cu 0.
            Atunci putem scrie:
        </p>
        <p style="text-align:center;">
            y₁ = +√RHS(x) si y₂ = −√RHS(x)
        </p>

        <h3>4. Exemple de puncte calculate pentru cateva valori x</h3>
        <p>
            Alegem cateva valori simple pentru x (de exemplu: −2, −1, −0.5, 0, 0.5, 1, 2) si calculam
            pas cu pas expresiile:
        </p>

        <table>
            <thead>
                <tr>
                    <th>x</th>
                    <th>Numarator: x³ + A·x² + x</th>
                    <th>Numitor: B</th>
                    <th>RHS(x) = (x³ + A·x² + x) / B</th>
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
                    <td>{{ "%.5f"|format(s.B) }}</td>
                    <td>
                        {% if s.rhs is not none %}
                            {{ "%.5f"|format(s.rhs) }}
                        {% else %}
                            -
                        {% endif %}
                    </td>
                    <td>
                        {% if s.valid %}
                            Da (RHS(x) ≥ 0 si B ≠ 0)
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
            Pentru a desena curba, alegem un interval pentru x, de exemplu de la −3 la 3,
            impartit in foarte multe puncte (de exemplu 1000 de valori).
            Pentru fiecare valoare x calculam:
        </p>
        <p style="text-align:center;">
            RHS(x) = (x³ + A·x² + x) / B
        </p>
        <p>
            Pastram doar punctele pentru care:
        </p>
        <ul>
            <li>B este diferit de 0 (altfel nu putem imparti);</li>
            <li>RHS(x) este mai mare sau egal cu 0 (pentru ca radicalul sa fie real).</li>
        </ul>
        <p>
            Pentru aceste puncte, calculam y₁ = +√RHS(x) si y₂ = −√RHS(x) si reprezentam grafic
            toate punctele (x, y₁) si (x, y₂). Astfel obtinem desenul curbei Montgomery
            pentru valorile alese ale coeficientilor A si B.
        </p>
    </div>
    {% endif %}

    <div class="author">
        <strong>Informatii despre autor</strong><br>
        Autor:      Marius Iulian Mihailescu, Dr.<br>
        Afiliere:   Master <i>Securitatea Sistemelor Informatice si a Comunicatiilor</i>, Facultatea de Inginerie si Informatica, Universitatea <i>Spiru Haret</i><br>
        E-mail:     m.mihailescu.mi@spiruharet.ro<br>        
        Proiect demonstrativ: Curbe eliptice in forma Montgomery<br>
        Pentru:     Disciplina Criptografie si Criptanaliza
    </div>
</main>
</body>
</html>
"""


def genereaza_grafic(A: float, B: float) -> str:
    """
    Genereaza imaginea curbei Montgomery B·y² = x³ + A·x² + x ca PNG base64.
    """
    if abs(B) < 1e-9:
        # B prea aproape de 0: nu putem reprezenta in forma Montgomery
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "B este foarte aproape de 0.\nNu putem desena forma Montgomery.",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    else:
        x = np.linspace(-3, 3, 1000)
        num = x**3 + A * x**2 + x
        rhs = num / B

        # Pastram doar valorile pentru care RHS(x) >= 0 (solutii reale)
        mask_real = rhs >= 0
        x_valid = x[mask_real]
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
            ax.set_title(f"Curba Montgomery: {B}·y² = x³ + {A}·x² + x")
            ax.grid(True)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("ascii")
    return img_base64


def calc_puncte_demo(A: float, B: float, xs=None, max_points: int = 7):
    """
    Calculeaza cateva puncte discrete pentru curba
    B·y² = x³ + A·x² + x, pentru explicatia "pas cu pas".
    """
    if xs is None:
        xs = [-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0]

    steps = []
    for x in xs[:max_points]:
        x = float(x)
        num = x**3 + A * x**2 + x
        if abs(B) < 1e-9:
            rhs = None
            valid = False
            y_plus = None
            y_minus = None
        else:
            rhs = num / B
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
                "B": float(B),
                "rhs": None if rhs is None else float(rhs),
                "valid": valid,
                "y_plus": y_plus,
                "y_minus": y_minus
            })
        )
    return steps


@app.route("/", methods=["GET", "POST"])
def index():
    A = None
    B = None
    A_float = None
    B_float = None
    plot_data = None
    error = None
    steps = None
    A2_minus_4 = None
    A2_minus_4_zero = False
    B_zero = False

    # Valorile demo (poti schimba dupa preferinte)
    DEMO_A = 2.0
    DEMO_B = 1.0

    if request.method == "POST":
        action = request.form.get("action")
        if action == "demo":
            A_float = DEMO_A
            B_float = DEMO_B
            A = str(DEMO_A)
            B = str(DEMO_B)
        else:
            try:
                A_str = request.form.get("A", "0").replace(",", ".")
                B_str = request.form.get("B", "1").replace(",", ".")
                A_float = float(A_str)
                B_float = float(B_str)
                A = A_str
                B = B_str
            except ValueError:
                error = "Introduceti valori numerice valide pentru A si B (exemplu: 2, -1.5, 0.75)."
                A_str = request.form.get("A", "")
                B_str = request.form.get("B", "")
                return render_template_string(
                    HTML_TEMPLATE,
                    A=A_str,
                    B=B_str,
                    plot_data=None,
                    error=error,
                    steps=None,
                    A2_minus_4=0.0,
                    A2_minus_4_zero=False,
                    B_zero=False,
                )

        plot_data = genereaza_grafic(A_float, B_float)
        steps = calc_puncte_demo(A_float, B_float)
        A2_minus_4 = A_float**2 - 4.0
        A2_minus_4_zero = abs(A2_minus_4) < 1e-9
        B_zero = abs(B_float) < 1e-9

    A_display = "" if A is None else A
    B_display = "" if B is None else B

    return render_template_string(
        HTML_TEMPLATE,
        A=A_display,
        B=B_display,
        plot_data=plot_data,
        error=error,
        steps=steps,
        A2_minus_4=A2_minus_4 if A2_minus_4 is not None else 0.0,
        A2_minus_4_zero=A2_minus_4_zero,
        B_zero=B_zero,
    )


if __name__ == "__main__":
    app.run(debug=True)
