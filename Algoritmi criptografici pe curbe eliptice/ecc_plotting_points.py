#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import tkinter as tk  # importam tkinter si il redenumim ca tk pentru simplitate
from tkinter import messagebox  # importam messagebox pentru afisare de mesaje de eroare
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # importam clasa pentru a integra matplotlib in tkinter
from matplotlib.figure import Figure  # importam Figure pentru a crea grafice matplotlib


def compute_points_on_curve(p, a, b):
    # functie care calculeaza punctele curbei eliptice peste campul finit F_p
    points = []  # lista in care vom stoca toate punctele (x, y) care satisfac ecuatia
    for x in range(p):  # parcurgem toate valorile posibile pentru x in F_p
        rhs = (x**3 + a * x + b) % p  # calculam partea dreapta a ecuatiei: x^3 + a*x + b (mod p)
        for y in range(p):  # parcurgem toate valorile posibile pentru y
            lhs = (y * y) % p  # calculam partea stanga a ecuatiei: y^2 (mod p)
            if lhs == rhs:  # verificam daca egalitatea y^2 == x^3 + a*x + b (mod p) este satisfacuta
                points.append((x, y))  # daca da, adaugam punctul (x, y) in lista
    return points  # returnam lista de puncte gasite


def plot_curve():
    # functie apelata cand se apasa butonul "Deseneaza curba"
    try:
        p = int(entry_p.get())  # citim valoarea lui p din campul de text si o convertim in int
        a = int(entry_a.get())  # citim valoarea lui a din campul de text si o convertim in int
        b = int(entry_b.get())  # citim valoarea lui b din campul de text si o convertim in int
    except ValueError:
        messagebox.showerror("Eroare", "Introdu valori intregi pentru p, a, b.")  # afisam mesaj de eroare daca conversia esueaza
        return  # iesim din functie daca datele nu sunt valide

    if p <= 2:
        # verificam daca p este suficient de mare pentru a avea o curba interesanta
        messagebox.showerror("Eroare", "p trebuie sa fie un numar prim mai mare decat 2.")  # afisam mesaj de eroare
        return  # iesim din functie

    try:
        points = compute_points_on_curve(p, a, b)  # apelam functia care calculeaza punctele curbei
    except Exception as e:
        # in caz de eroare neasteptata la calcul, afisam mesajul de eroare
        messagebox.showerror("Eroare la calcul", str(e))  # afisam textul exceptiei
        return  # iesim din functie

    if not points:
        # daca lista de puncte este goala, inseamna ca nu exista solutii
        messagebox.showinfo("Info", "Nu au fost gasite puncte pe curba pentru acesti parametri.")  # afisam mesaj informativ
        return  # iesim din functie

    xs = [pnt[0] for pnt in points]  # extragem toate coordonatele x ale punctelor
    ys = [pnt[1] for pnt in points]  # extragem toate coordonatele y ale punctelor

    fig.clear()  # curatam orice desen anterior din figura matplotlib
    ax = fig.add_subplot(111)  # adaugam un subplot (axa) in figura
    ax.scatter(xs, ys)  # desenam punctele ca scatter plot
    ax.set_title(f"Curba eliptica: y^2 = x^3 + {a}x + {b} (mod {p})")  # setam titlul graficului
    ax.set_xlabel("x")  # eticheta pentru axa x
    ax.set_ylabel("y")  # eticheta pentru axa y
    ax.grid(True)  # activam grila pe grafic

    canvas.draw()  # redesenam canvasul pentru a afisa noul grafic


# crearea ferestrei principale tkinter
root = tk.Tk()  # cream fereastra principala
root.title("Vizualizare curba eliptica peste F_p")  # setam titlul ferestrei

# cadru pentru inputuri
input_frame = tk.Frame(root)  # cream un frame pentru elementele de input
input_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)  # plasam frame-ul in partea de sus cu margini

label_p = tk.Label(input_frame, text="p (prim mic, ex: 97):")  # eticheta pentru p
label_p.grid(row=0, column=0, sticky="w")  # pozitionam eticheta in grid pe randul 0, coloana 0

entry_p = tk.Entry(input_frame)  # camp de text pentru p
entry_p.grid(row=0, column=1, padx=5)  # pozitionam campul de text pe randul 0, coloana 1
entry_p.insert(0, "97")  # setam valoarea implicita a lui p

label_a = tk.Label(input_frame, text="a:")  # eticheta pentru a
label_a.grid(row=1, column=0, sticky="w")  # pozitionam eticheta pe randul 1, coloana 0

entry_a = tk.Entry(input_frame)  # camp de text pentru a
entry_a.grid(row=1, column=1, padx=5)  # pozitionam campul de text pe randul 1, coloana 1
entry_a.insert(0, "0")  # valoare implicita pentru a (de exemplu 0)

label_b = tk.Label(input_frame, text="b:")  # eticheta pentru b
label_b.grid(row=2, column=0, sticky="w")  # pozitionam eticheta pe randul 2, coloana 0

entry_b = tk.Entry(input_frame)  # camp de text pentru b
entry_b.grid(row=2, column=1, padx=5)  # pozitionam campul de text pe randul 2, coloana 1
entry_b.insert(0, "4")  # valoare implicita pentru b (ex: 4 pentru curba y^2 = x^3 + 4 mod 97)

draw_button = tk.Button(input_frame, text="Deseneaza curba", command=plot_curve)  # buton pentru a desena curba
draw_button.grid(row=3, column=0, columnspan=2, pady=5)  # pozitionam butonul pe randul 3, ocupand 2 coloane

# creare figura matplotlib
fig = Figure(figsize=(5, 4), dpi=100)  # cream o figura matplotlib cu dimensiune si rezolutie specificata

canvas = FigureCanvasTkAgg(fig, master=root)  # cream un canvas care va desena figura in fereastra tkinter
canvas_widget = canvas.get_tk_widget()  # obtinem widgetul tkinter asociat canvasului
canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)  # plasam widgetul in fereastra si il lasam sa se extinda

# pornim bucla principala a interfetei grafice
root.mainloop()  # rulam loop-ul principal tkinter (aplicatia ramane deschisa pana la inchidere)
