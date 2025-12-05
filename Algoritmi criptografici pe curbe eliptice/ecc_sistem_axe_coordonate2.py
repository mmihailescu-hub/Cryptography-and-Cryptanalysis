#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import tkinter as tk  # importam tkinter si il redenumim ca tk pentru simplitate
from tkinter import messagebox  # importam messagebox pentru afisare de mesaje
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # integrare matplotlib in tkinter
from matplotlib.figure import Figure  # importam clasa Figure pentru grafice
import hashlib  # importam hashlib pentru SHA256 folosit la ECDSA


# variabile globale pentru curba si puncte
current_p = None  # va tine valoarea curenta a lui p
current_a = None  # va tine valoarea curenta a lui a
current_b = None  # va tine valoarea curenta a lui b
current_points = []  # lista cu toate punctele de pe curba
current_G = None  # punctul generator G
current_n = None  # ordinul n al lui G


def modinv(k, m):
    # functie pentru calcularea inversului modular al lui k modulo m
    k = k % m  # reducem k modulo m
    if k == 0:  # daca k este 0, nu are invers
        raise ZeroDivisionError("Nu exista invers modular pentru 0")  # aruncam eroare
    # initializam variabilele pentru algoritmul extins al lui Euclid
    s, old_s = 0, 1  # coeficientii s
    t, old_t = 1, 0  # coeficientii t
    r, old_r = m, k  # resturile r
    while r != 0:  # bucla pana cand r devine 0
        q = old_r // r  # calculam catul q
        old_r, r = r, old_r - q * r  # actualizam resturile
        old_s, s = s, old_s - q * s  # actualizam coeficientii s
        old_t, t = t, old_t - q * t  # actualizam coeficientii t
    if old_r != 1:  # daca gcd(k, m) nu este 1
        raise ValueError("k nu are invers modular modulo m")  # aruncam eroare
    return old_s % m  # returnam inversul modular pozitiv


def is_on_curve(point, p, a, b):
    # verifica daca un punct se afla pe curba y^2 = x^3 + a x + b (mod p)
    if point is None:  # daca punctul este None, este punctul la infinit
        return True  # punctul la infinit este considerat pe curba
    x, y = point  # extragem coordonatele x si y
    lhs = (y * y) % p  # calculam partea stanga y^2 mod p
    rhs = (x * x * x + a * x + b) % p  # calculam partea dreapta x^3 + a x + b mod p
    return lhs == rhs  # returnam True daca egalitatea este satisfacuta


def point_add(P, Q, p, a):
    # adunarea a doua puncte P si Q pe curba
    if P is None:  # daca P este punctul la infinit
        return Q  # rezultatul este Q
    if Q is None:  # daca Q este punctul la infinit
        return P  # rezultatul este P

    x1, y1 = P  # coordonatele lui P
    x2, y2 = Q  # coordonatele lui Q

    if x1 == x2 and (y1 + y2) % p == 0:  # daca P si Q sunt opuse
        return None  # rezultatul este punctul la infinit

    if P == Q:  # cazul de dublare a punctului
        num = (3 * x1 * x1 + a) % p  # numaratorul pantei
        den = (2 * y1) % p  # numitorul pantei
    else:  # cazul de adunare a doua puncte diferite
        num = (y2 - y1) % p  # numaratorul pantei
        den = (x2 - x1) % p  # numitorul pantei

    inv_den = modinv(den, p)  # calculam inversul modular al lui den
    lam = (num * inv_den) % p  # panta dreptei lam

    x3 = (lam * lam - x1 - x2) % p  # coordonata x a rezultatului
    y3 = (lam * (x1 - x3) - y1) % p  # coordonata y a rezultatului

    return (x3, y3)  # returnam punctul rezultat


def scalar_mult(k, P, p, a):
    # inmultirea unui punct P cu scalarul k folosind algoritm double-and-add
    if k == 0 or P is None:  # daca k este 0 sau P este punctul la infinit
        return None  # rezultatul este punctul la infinit
    if k < 0:  # daca k este negativ
        x, y = P  # extragem coordonatele
        P_neg = (x, (-y) % p)  # calculam -P
        return scalar_mult(-k, P_neg, p, a)  # apel recursiv cu k pozitiv

    result = None  # initializam rezultatul ca punct la infinit
    addend = P  # addend este punctul curent

    while k > 0:  # cat timp mai avem biti in k
        if k & 1:  # daca bitul curent este 1
            result = point_add(result, addend, p, a)  # adaugam addend la rezultat
        addend = point_add(addend, addend, p, a)  # dublam addend
        k >>= 1  # shiftam k la dreapta (impartim la 2)

    return result  # returnam rezultatul k * P


def compute_points_on_curve(p, a, b):
    # calculeaza toate punctele de pe curba peste F_p
    points = []  # lista de puncte
    for x in range(p):  # parcurgem toate valorile x din F_p
        rhs = (x**3 + a * x + b) % p  # calculam partea dreapta
        for y in range(p):  # parcurgem toate valorile y
            lhs = (y * y) % p  # calculam y^2 mod p
            if lhs == rhs:  # verificam egalitatea
                points.append((x, y))  # adaugam punctul (x, y)
    return points  # returnam lista de puncte


def hash_message_to_int(message):
    # calculeaza SHA256 al mesajului si il converteste la int
    data = message.encode()  # convertim mesajul in bytes
    h = hashlib.sha256(data).digest()  # calculam hash SHA256
    z = int.from_bytes(h, byteorder="big")  # convertim hash-ul in int
    return z  # returnam valoarea int


def read_int_from_entry(entry, name):
    # citeste un int dintr-un Entry cu mesaj de eroare prietenos
    text = entry.get().strip()  # luam textul si eliminam spatiile
    if not text:  # daca textul este gol
        raise ValueError(f"Campul {name} este gol")  # aruncam eroare
    try:
        value = int(text, 0)  # convertim folosind baza auto (10 sau 16 cu 0x)
    except ValueError:
        raise ValueError(f"Valoare nevalida pentru {name}")  # eroare la conversie
    return value  # returnam valoarea intreaga


def update_curve():
    # actualizeaza curba (puncte + desen) cand se schimba p, a, b
    global current_p, current_a, current_b, current_points  # folosim variabile globale
    try:
        p = read_int_from_entry(entry_p, "p")  # citim p
        a = read_int_from_entry(entry_a, "a")  # citim a
        b = read_int_from_entry(entry_b, "b")  # citim b
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # afisam eroarea
        return  # iesim din functie

    if p <= 2:  # daca p este prea mic
        messagebox.showerror("Eroare", "p trebuie sa fie mai mare decat 2")  # eroare
        return  # iesim

    current_p, current_a, current_b = p, a, b  # actualizam variabilele globale

    try:
        points = compute_points_on_curve(p, a, b)  # calculam punctele curbei
    except Exception as e:
        messagebox.showerror("Eroare calcul curba", str(e))  # eroare la calcul
        return  # iesim

    current_points = points  # salvam punctele gasite
    draw_all_points(highlights=None, line_points=None)  # redesenam curba fara highlight


def draw_all_points(highlights=None, line_points=None):
    # deseneaza toate punctele curbei si punctele evidentiale
    fig.clear()  # curatam figura
    ax = fig.add_subplot(111)  # adaugam axa

    if current_points:  # daca avem puncte calculate
        xs = [pnt[0] for pnt in current_points]  # lista de x  (x,y) = pnt[0]=x, pnt[1]=y
        ys = [pnt[1] for pnt in current_points]  # lista de y
        ax.scatter(xs, ys, color="lightblue", s=20, label="Puncte curba")  # desenam toate punctele

    if current_p is not None:  # daca avem un p curent
        ax.set_xlim(-2, current_p + 2)  # setam limitele axei X
        ax.set_ylim(-2, current_p + 2)  # setam limitele axei Y

        step = max(1, current_p // 20)  # calculam pasul pentru marcaje
        ax.set_xticks(range(0, current_p, step))  # setam ticks X
        ax.set_yticks(range(0, current_p, step))  # setam ticks Y

    ax.grid(True, linestyle="--", linewidth=0.5)  # activam grila
    ax.axhline(0, color="black", linewidth=1)  # desenam axa X
    ax.axvline(0, color="black", linewidth=1)  # desenam axa Y

    ax.set_aspect("equal", adjustable="box")  # pastram raportul 1:1
    if current_a is not None and current_b is not None and current_p is not None:
        ax.set_title(f"y^2 = x^3 + {current_a}x + {current_b} (mod {current_p})")  # setam titlul
    ax.set_xlabel("x (mod p)")  # eticheta axa X
    ax.set_ylabel("y (mod p)")  # eticheta axa Y

    if line_points is not None:  # daca avem puncte pentru o linie
        (x1, y1), (x2, y2) = line_points  # extragem cele doua puncte
        ax.plot([x1, x2], [y1, y2], color="gray", linestyle="-", linewidth=1, label="Dreapta P-Q")  # desenam linia

    if highlights:  # daca avem puncte evidentiale
        for label, (pt, color, marker) in highlights.items():  # iteram prin dictionar
            if pt is None:  # sarim daca punctul este None
                continue
            x, y = pt  # extragem coordonatele
            ax.scatter([x], [y], color=color, s=60, marker=marker, label=label)  # desenam punctul

    if highlights:
        ax.legend(loc="best")  # afisam legenda daca avem puncte evidentiale

    canvas.draw()  # redesenam canvasul


def set_generator():
    # seteaza punctul generator G si ordinul n
    global current_G, current_n  # folosim variabile globale
    if current_p is None:
        messagebox.showerror("Eroare", "Mai intai seteaza p, a, b si deseneaza curba")  # eroare
        return
    try:
        gx = read_int_from_entry(entry_gx, "Gx")  # citim Gx
        gy = read_int_from_entry(entry_gy, "Gy")  # citim Gy
        n = read_int_from_entry(entry_n, "n")  # citim n
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # afisam eroarea
        return

    G = (gx % current_p, gy % current_p)  # normalizam coordonatele modulo p
    if not is_on_curve(G, current_p, current_a, current_b):  # verificam daca G este pe curba
        messagebox.showerror("Eroare", "Punctul G nu este pe curba")  # eroare
        return

    current_G = G  # salvam generatorul
    current_n = n  # salvam ordinul n

    highlights = {"G": (current_G, "red", "o")}  # pregatim highlight pentru G
    draw_all_points(highlights=highlights, line_points=None)  # redesenam curba cu G marcat


def show_p_q():
    # deseneaza punctele P si Q pe curba
    if current_p is None:
        messagebox.showerror("Eroare", "Mai intai seteaza curba si G")  # mesaj
        return
    try:
        px = read_int_from_entry(entry_px, "Px")  # citim Px
        py = read_int_from_entry(entry_py, "Py")  # citim Py
        qx = read_int_from_entry(entry_qx, "Qx")  # citim Qx
        qy = read_int_from_entry(entry_qy, "Qy")  # citim Qy
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # afisam eroarea
        return

    P = (px % current_p, py % current_p)  # normalizam P
    Q = (qx % current_p, qy % current_p)  # normalizam Q

    if not is_on_curve(P, current_p, current_a, current_b):  # verificam P
        messagebox.showerror("Eroare", "P nu este pe curba")  # mesaj
        return
    if not is_on_curve(Q, current_p, current_a, current_b):  # verificam Q
        messagebox.showerror("Eroare", "Q nu este pe curba")  # mesaj
        return

    highlights = {
        "P": (P, "green", "o"),  # punctul P in verde
        "Q": (Q, "purple", "s"),  # punctul Q in mov
    }
    if current_G is not None:
        highlights["G"] = (current_G, "red", "o")  # adaugam si G daca exista

    draw_all_points(highlights=highlights, line_points=None)  # desenam punctele


def compute_p_plus_q():
    # calculeaza si deseneaza P + Q
    if current_p is None:
        messagebox.showerror("Eroare", "Mai intai seteaza curba")  # mesaj
        return
    try:
        px = read_int_from_entry(entry_px, "Px")  # Px
        py = read_int_from_entry(entry_py, "Py")  # Py
        qx = read_int_from_entry(entry_qx, "Qx")  # Qx
        qy = read_int_from_entry(entry_qy, "Qy")  # Qy
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    P = (px % current_p, py % current_p)  # P normalizat
    Q = (qx % current_p, qy % current_p)  # Q normalizat

    if not is_on_curve(P, current_p, current_a, current_b):
        messagebox.showerror("Eroare", "P nu este pe curba")  # mesaj
        return
    if not is_on_curve(Q, current_p, current_a, current_b):
        messagebox.showerror("Eroare", "Q nu este pe curba")  # mesaj
        return

    try:
        R = point_add(P, Q, current_p, current_a)  # calculam R = P + Q
    except Exception as e:
        messagebox.showerror("Eroare", f"Eroare la P+Q: {e}")  # eroare
        return

    if R is None:
        messagebox.showinfo("Info", "P + Q = punctul la infinit")  # informare
        highlights = {
            "P": (P, "green", "o"),
            "Q": (Q, "purple", "s"),
        }
        if current_G is not None:
            highlights["G"] = (current_G, "red", "o")
        draw_all_points(highlights=highlights, line_points=None)
        return

    rx, ry = R  # coordonatele lui R
    entry_rx.delete(0, tk.END)  # stergem continutul vechi
    entry_rx.insert(0, str(rx))  # afisam rx
    entry_ry.delete(0, tk.END)  # stergem continutul vechi
    entry_ry.insert(0, str(ry))  # afisam ry

    highlights = {
        "P": (P, "green", "o"),
        "Q": (Q, "purple", "s"),
        "P+Q": (R, "orange", "D"),
    }
    if current_G is not None:
        highlights["G"] = (current_G, "red", "o")

    line_points = (P, Q)  # dreapta pentru linia prin P si Q
    draw_all_points(highlights=highlights, line_points=line_points)  # desenam tot


def compute_neg_p():
    # calculeaza -P si il afiseaza
    if current_p is None:
        messagebox.showerror("Eroare", "Mai intai seteaza curba")  # mesaj
        return
    try:
        px = read_int_from_entry(entry_px, "Px")  # Px
        py = read_int_from_entry(entry_py, "Py")  # Py
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    P = (px % current_p, py % current_p)  # normalizam P

    if not is_on_curve(P, current_p, current_a, current_b):  # verificam P
        messagebox.showerror("Eroare", "P nu este pe curba")  # mesaj
        return

    negP = (P[0], (-P[1]) % current_p)  # calculam -P

    entry_rx.delete(0, tk.END)  # afisam rezultatul in campurile R
    entry_rx.insert(0, str(negP[0]))
    entry_ry.delete(0, tk.END)
    entry_ry.insert(0, str(negP[1]))

    highlights = {
        "P": (P, "green", "o"),
        "-P": (negP, "brown", "x"),
    }
    if current_G is not None:
        highlights["G"] = (current_G, "red", "o")

    draw_all_points(highlights=highlights, line_points=None)  # desenam P si -P


def compute_kP():
    # calculeaza k * P si afiseaza rezultatul
    if current_p is None:
        messagebox.showerror("Eroare", "Mai intai seteaza curba")  # mesaj
        return
    try:
        px = read_int_from_entry(entry_px, "Px")  # Px
        py = read_int_from_entry(entry_py, "Py")  # Py
        k = read_int_from_entry(entry_k, "k")  # k
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    P = (px % current_p, py % current_p)  # normalizam P

    if not is_on_curve(P, current_p, current_a, current_b):  # verificam P
        messagebox.showerror("Eroare", "P nu este pe curba")  # mesaj
        return

    try:
        kP = scalar_mult(k, P, current_p, current_a)  # calculam k * P
    except Exception as e:
        messagebox.showerror("Eroare", f"Eroare la k*P: {e}")  # eroare
        return

    if kP is None:
        messagebox.showinfo("Info", "k * P este punctul la infinit")  # informare
        return

    entry_rx.delete(0, tk.END)  # afisam rezultatul in campurile R
    entry_rx.insert(0, str(kP[0]))
    entry_ry.delete(0, tk.END)
    entry_ry.insert(0, str(kP[1]))

    highlights = {
        "P": (P, "green", "o"),
        "kP": (kP, "darkblue", "^"),
    }
    if current_G is not None:
        highlights["G"] = (current_G, "red", "o")

    draw_all_points(highlights=highlights, line_points=None)  # desenam P si kP


def do_ecdh():
    # demonstreaza ECDH: dA, dB -> chei publice si secret comun
    if current_p is None or current_G is None or current_n is None:
        messagebox.showerror("Eroare", "Seteaza curba, G si n mai intai")  # mesaj
        return
    try:
        dA = read_int_from_entry(entry_dA, "dA")  # cheia privata A
        dB = read_int_from_entry(entry_dB, "dB")  # cheia privata B
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    dA = dA % current_n  # normalizam dA modulo n
    dB = dB % current_n  # normalizam dB modulo n

    PA = scalar_mult(dA, current_G, current_p, current_a)  # cheie publica A
    PB = scalar_mult(dB, current_G, current_p, current_a)  # cheie publica B

    if PA is None or PB is None:
        messagebox.showerror("Eroare", "Cheie publica invalida")  # mesaj
        return

    SA = scalar_mult(dA, PB, current_p, current_a)  # secret comun din perspectiva A
    SB = scalar_mult(dB, PA, current_p, current_a)  # secret comun din perspectiva B

    if SA != SB:
        text_ecdh = "ECDH esuat: secretele nu coincid"  # mesaj
    else:
        text_ecdh = (
            f"PA = {PA}\n"
            f"PB = {PB}\n"
            f"Secret comun S = {SA}"
        )  # construim textul

    text_ecdh_result.config(state="normal")  # facem textul editabil temporar
    text_ecdh_result.delete("1.0", tk.END)  # stergem vechiul continut
    text_ecdh_result.insert(tk.END, text_ecdh)  # inseram noul text
    text_ecdh_result.config(state="disabled")  # blocam editarea

    highlights = {
        "G": (current_G, "red", "o"),
        "PA": (PA, "green", "o"),
        "PB": (PB, "purple", "s"),
        "S": (SA, "orange", "D"),
    }
    draw_all_points(highlights=highlights, line_points=None)  # desenam punctele ECDH


def do_ecdsa_sign():
    # semneaza un mesaj folosind ECDSA pe curba mica
    if current_p is None or current_G is None or current_n is None:
        messagebox.showerror("Eroare", "Seteaza curba, G si n mai intai")  # mesaj
        return
    try:
        d = read_int_from_entry(entry_d_sign, "d (privat)")  # cheia privata d
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    d = d % current_n  # normalizam d modulo n
    if d == 0:
        messagebox.showerror("Eroare", "d nu poate fi 0 modulo n")  # mesaj
        return

    message = entry_msg_sign.get().strip()  # luam mesajul de semnat
    if not message:
        messagebox.showerror("Eroare", "Mesajul este gol")  # mesaj
        return

    try:
        k = read_int_from_entry(entry_k_sign, "k")  # k efemer
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    k = k % current_n  # normalizam k modulo n
    if k == 0:
        messagebox.showerror("Eroare", "k nu poate fi 0 modulo n")  # mesaj
        return

    z = hash_message_to_int(message)  # hash-ul mesajului
    try:
        R = scalar_mult(k, current_G, current_p, current_a)  # R = k * G
    except Exception as e:
        messagebox.showerror("Eroare", f"Eroare la k*G: {e}")  # mesaj
        return

    if R is None:
        messagebox.showerror("Eroare", "k * G este punct la infinit")  # mesaj
        return

    Rx, Ry = R  # extragem coordonatele
    r = Rx % current_n  # r = Rx mod n
    if r == 0:
        messagebox.showerror("Eroare", "r a iesit 0, alege alt k")  # mesaj
        return

    try:
        k_inv = modinv(k, current_n)  # inversul lui k modulo n
    except Exception as e:
        messagebox.showerror("Eroare", f"Nu pot inversa k: {e}")  # mesaj
        return

    s = (k_inv * (z + r * d)) % current_n  # s = k_inv * (z + r*d) mod n
    if s == 0:
        messagebox.showerror("Eroare", "s a iesit 0, alege alt k")  # mesaj
        return

    entry_r_sign.delete(0, tk.END)  # afisam r in camp
    entry_r_sign.insert(0, str(r))
    entry_s_sign.delete(0, tk.END)  # afisam s in camp
    entry_s_sign.insert(0, str(s))

    text_ecdsa_result.config(state="normal")  # text box editabil temporar
    text_ecdsa_result.delete("1.0", tk.END)  # stergem vechiul continut
    text_ecdsa_result.insert(
        tk.END,
        f"Mesaj: {message}\nR = {R}\nr = {r}\ns = {s}\n"
    )  # afisam detalii
    text_ecdsa_result.config(state="disabled")  # blocam editarea

    Q = scalar_mult(d, current_G, current_p, current_a)  # cheia publica Q
    highlights = {
        "G": (current_G, "red", "o"),
        "Q": (Q, "green", "o"),
        "R": (R, "orange", "D"),
    }
    draw_all_points(highlights=highlights, line_points=None)  # desenam punctele relevante


def do_ecdsa_verify():
    # verifica o semnatura ECDSA
    if current_p is None or current_G is None or current_n is None:
        messagebox.showerror("Eroare", "Seteaza curba, G si n mai intai")  # mesaj
        return
    try:
        qx = read_int_from_entry(entry_qx_ver, "Qx")  # coordonata x a lui Q
        qy = read_int_from_entry(entry_qy_ver, "Qy")  # coordonata y a lui Q
        r = read_int_from_entry(entry_r_ver, "r")  # r semnatura
        s = read_int_from_entry(entry_s_ver, "s")  # s semnatura
    except ValueError as e:
        messagebox.showerror("Eroare", str(e))  # mesaj
        return

    Q = (qx % current_p, qy % current_p)  # normalizam Q

    if not is_on_curve(Q, current_p, current_a, current_b):  # verificam Q
        messagebox.showerror("Eroare", "Q nu este pe curba")  # mesaj
        return

    if r <= 0 or r >= current_n or s <= 0 or s >= current_n:  # verificam r si s
        messagebox.showerror("Eroare", "r sau s nu sunt in intervalul (0, n)")  # mesaj
        return

    message = entry_msg_ver.get().strip()  # mesajul original
    if not message:
        messagebox.showerror("Eroare", "Mesajul este gol")  # mesaj
        return

    z = hash_message_to_int(message)  # hash-ul mesajului

    try:
        w = modinv(s, current_n)  # w = s^{-1} mod n
    except Exception as e:
        messagebox.showerror("Eroare", f"Nu pot inversa s: {e}")  # mesaj
        return

    u1 = (z * w) % current_n  # u1 = z * w mod n
    u2 = (r * w) % current_n  # u2 = r * w mod n

    X1 = scalar_mult(u1, current_G, current_p, current_a)  # u1 * G
    X2 = scalar_mult(u2, Q, current_p, current_a)  # u2 * Q
    X = point_add(X1, X2, current_p, current_a)  # X = X1 + X2

    if X is None:
        ok = False  # semnatura invalida
    else:
        xX, yX = X  # coordonatele lui X
        v = xX % current_n  # v = xX mod n
        ok = (v == r)  # verificam conditia

    if ok:
        text = "Semnatura este VALIDA"  # mesaj
    else:
        text = "Semnatura este INVALIDA"  # mesaj

    text_ecdsa_result.config(state="normal")  # text box editabil
    text_ecdsa_result.delete("1.0", tk.END)  # stergem vechiul continut
    text_ecdsa_result.insert(tk.END, text)  # afisam rezultatul
    text_ecdsa_result.config(state="disabled")  # blocam editarea

    highlights = {
        "G": (current_G, "red", "o"),
        "Q": (Q, "green", "o"),
    }
    draw_all_points(highlights=highlights, line_points=None)  # desenam G si Q


def demo_complet():
    # ruleaza automat un demo complet cu curba mica p=97, a=0, b=4, G=(2,20), n=31
    # seteaza parametrii curbei
    entry_p.delete(0, tk.END)  # stergem vechiul p
    entry_p.insert(0, "97")  # p = 97
    entry_a.delete(0, tk.END)  # stergem a
    entry_a.insert(0, "0")  # a = 0
    entry_b.delete(0, tk.END)  # stergem b
    entry_b.insert(0, "4")  # b = 4

    update_curve()  # desenam curba

    # seteaza G si n
    entry_gx.delete(0, tk.END)
    entry_gx.insert(0, "2")  # Gx = 2
    entry_gy.delete(0, tk.END)
    entry_gy.insert(0, "20")  # Gy = 20
    entry_n.delete(0, tk.END)
    entry_n.insert(0, "31")  # n = 31

    set_generator()  # setam G

    # seteaza P, Q, k pentru exemple
    entry_px.delete(0, tk.END)
    entry_px.insert(0, "2")  # P.x = 2
    entry_py.delete(0, tk.END)
    entry_py.insert(0, "20")  # P.y = 20
    entry_qx.delete(0, tk.END)
    entry_qx.insert(0, "25")  # Q.x = 25 (5G)
    entry_qy.delete(0, tk.END)
    entry_qy.insert(0, "20")  # Q.y = 20
    entry_k.delete(0, tk.END)
    entry_k.insert(0, "5")  # k = 5

    # seteaza ECDH dA, dB
    entry_dA.delete(0, tk.END)
    entry_dA.insert(0, "5")  # dA = 5
    entry_dB.delete(0, tk.END)
    entry_dB.insert(0, "12")  # dB = 12

    do_ecdh()  # ruleaza ECDH

    # seteaza ECDSA semnare: d, mesaj, k
    entry_d_sign.delete(0, tk.END)
    entry_d_sign.insert(0, "7")  # d = 7
    entry_msg_sign.delete(0, tk.END)
    entry_msg_sign.insert(0, "mesaj de test")  # mesaj de test
    entry_k_sign.delete(0, tk.END)
    entry_k_sign.insert(0, "11")  # k = 11

    do_ecdsa_sign()  # semneaza

    # dupa semnare, completam automat campurile pentru verificare
    # calculam cheia publica Q = d * G
    try:
        d_val = int(entry_d_sign.get(), 0)  # citim d din camp
    except ValueError:
        d_val = 7  # fallback
    if current_p is not None and current_G is not None and current_a is not None:
        Q = scalar_mult(d_val % current_n, current_G, current_p, current_a)  # calculam Q
    else:
        Q = None

    if Q is not None:
        qx, qy = Q  # coordonatele lui Q
        entry_qx_ver.delete(0, tk.END)
        entry_qx_ver.insert(0, str(qx))  # Qx pentru verificare
        entry_qy_ver.delete(0, tk.END)
        entry_qy_ver.insert(0, str(qy))  # Qy pentru verificare

    # copiem mesajul, r si s din semnare in verificar
    entry_msg_ver.delete(0, tk.END)
    entry_msg_ver.insert(0, entry_msg_sign.get())  # mesaj verificare

    entry_r_ver.delete(0, tk.END)
    entry_r_ver.insert(0, entry_r_sign.get())  # r verificare

    entry_s_ver.delete(0, tk.END)
    entry_s_ver.insert(0, entry_s_sign.get())  # s verificare

    do_ecdsa_verify()  # rulam verificarea semnaturii


# creare fereastra principala
root = tk.Tk()  # cream fereastra
root.title("Curba eliptica - vizualizare, ECDH, ECDSA")  # setam titlul


# frame pentru parametrii curbei
frame_curve = tk.LabelFrame(root, text="Parametri curba")  # frame cu titlu
frame_curve.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)  # plasare sus

tk.Label(frame_curve, text="p:").grid(row=0, column=0, sticky="w")  # label p
entry_p = tk.Entry(frame_curve, width=10)  # entry p
entry_p.grid(row=0, column=1)
entry_p.insert(0, "97")  # valoare implicita

tk.Label(frame_curve, text="a:").grid(row=0, column=2, sticky="w")  # label a
entry_a = tk.Entry(frame_curve, width=10)  # entry a
entry_a.grid(row=0, column=3)
entry_a.insert(0, "0")  # valoare implicita

tk.Label(frame_curve, text="b:").grid(row=0, column=4, sticky="w")  # label b
entry_b = tk.Entry(frame_curve, width=10)  # entry b
entry_b.grid(row=0, column=5)
entry_b.insert(0, "4")  # valoare implicita

btn_update_curve = tk.Button(frame_curve, text="Deseneaza curba", command=update_curve)  # buton desen curba
btn_update_curve.grid(row=0, column=6, padx=5)

# buton demo complet
btn_demo = tk.Button(frame_curve, text="Demo complet", command=demo_complet)  # buton demo
btn_demo.grid(row=0, column=7, padx=5)


# frame pentru generator si ordin n
frame_G = tk.LabelFrame(root, text="Generator G si ordin n")  # frame pentru G si n
frame_G.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

tk.Label(frame_G, text="Gx:").grid(row=0, column=0, sticky="w")  # label Gx
entry_gx = tk.Entry(frame_G, width=10)  # entry Gx
entry_gx.grid(row=0, column=1)
entry_gx.insert(0, "2")  # valoare implicita pentru exemplul p=97

tk.Label(frame_G, text="Gy:").grid(row=0, column=2, sticky="w")  # label Gy
entry_gy = tk.Entry(frame_G, width=10)  # entry Gy
entry_gy.grid(row=0, column=3)
entry_gy.insert(0, "20")  # valoare implicita

tk.Label(frame_G, text="n (ordin G):").grid(row=0, column=4, sticky="w")  # label n
entry_n = tk.Entry(frame_G, width=10)  # entry n
entry_n.grid(row=0, column=5)
entry_n.insert(0, "31")  # valoare implicita

btn_set_G = tk.Button(frame_G, text="Seteaza G", command=set_generator)  # buton set G
btn_set_G.grid(row=0, column=6, padx=5)


# frame pentru operatii cu puncte
frame_points = tk.LabelFrame(root, text="Operatii cu puncte (P, Q, R)")  # frame puncte
frame_points.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

tk.Label(frame_points, text="P.x:").grid(row=0, column=0, sticky="w")  # label Px
entry_px = tk.Entry(frame_points, width=8)  # entry Px
entry_px.grid(row=0, column=1)
entry_px.insert(0, "2")  # valoare implicita

tk.Label(frame_points, text="P.y:").grid(row=0, column=2, sticky="w")  # label Py
entry_py = tk.Entry(frame_points, width=8)  # entry Py
entry_py.grid(row=0, column=3)
entry_py.insert(0, "20")  # valoare implicita

tk.Label(frame_points, text="Q.x:").grid(row=1, column=0, sticky="w")  # label Qx
entry_qx = tk.Entry(frame_points, width=8)  # entry Qx
entry_qx.grid(row=1, column=1)
entry_qx.insert(0, "25")  # exemplu

tk.Label(frame_points, text="Q.y:").grid(row=1, column=2, sticky="w")  # label Qy
entry_qy = tk.Entry(frame_points, width=8)  # entry Qy
entry_qy.grid(row=1, column=3)
entry_qy.insert(0, "20")  # exemplu

tk.Label(frame_points, text="k:").grid(row=0, column=4, sticky="w")  # label k
entry_k = tk.Entry(frame_points, width=8)  # entry k
entry_k.grid(row=0, column=5)
entry_k.insert(0, "5")  # exemplu

tk.Label(frame_points, text="R.x:").grid(row=2, column=0, sticky="w")  # label Rx
entry_rx = tk.Entry(frame_points, width=8)  # entry Rx (rezultat)
entry_rx.grid(row=2, column=1)

tk.Label(frame_points, text="R.y:").grid(row=2, column=2, sticky="w")  # label Ry
entry_ry = tk.Entry(frame_points, width=8)  # entry Ry (rezultat)
entry_ry.grid(row=2, column=3)

btn_show_pq = tk.Button(frame_points, text="Deseneaza P si Q", command=show_p_q)  # buton P,Q
btn_show_pq.grid(row=0, column=6, padx=3)

btn_p_plus_q = tk.Button(frame_points, text="Calculeaza P+Q", command=compute_p_plus_q)  # buton P+Q
btn_p_plus_q.grid(row=1, column=6, padx=3)

btn_neg_p = tk.Button(frame_points, text="Calculeaza -P", command=compute_neg_p)  # buton -P
btn_neg_p.grid(row=2, column=4, padx=3)

btn_kP = tk.Button(frame_points, text="Calculeaza k*P", command=compute_kP)  # buton k*P
btn_kP.grid(row=2, column=5, padx=3)


# frame pentru ECDH
frame_ecdh = tk.LabelFrame(root, text="ECDH")  # frame pentru ECDH
frame_ecdh.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

tk.Label(frame_ecdh, text="dA:").grid(row=0, column=0, sticky="w")  # label dA
entry_dA = tk.Entry(frame_ecdh, width=10)  # entry dA
entry_dA.grid(row=0, column=1)
entry_dA.insert(0, "5")  # exemplu

tk.Label(frame_ecdh, text="dB:").grid(row=0, column=2, sticky="w")  # label dB
entry_dB = tk.Entry(frame_ecdh, width=10)  # entry dB
entry_dB.grid(row=0, column=3)
entry_dB.insert(0, "12")  # exemplu

btn_ecdh = tk.Button(frame_ecdh, text="Calculeaza ECDH", command=do_ecdh)  # buton ECDH
btn_ecdh.grid(row=0, column=4, padx=5)

text_ecdh_result = tk.Text(frame_ecdh, height=4, width=60, state="disabled")  # zona text rezultat ECDH
text_ecdh_result.grid(row=1, column=0, columnspan=5, pady=3)


# frame pentru ECDSA
frame_ecdsa = tk.LabelFrame(root, text="ECDSA")  # frame pentru ECDSA
frame_ecdsa.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

tk.Label(frame_ecdsa, text="d (privat):").grid(row=0, column=0, sticky="w")  # label d
entry_d_sign = tk.Entry(frame_ecdsa, width=10)  # entry d
entry_d_sign.grid(row=0, column=1)
entry_d_sign.insert(0, "7")  # exemplu

tk.Label(frame_ecdsa, text="Mesaj semnare:").grid(row=0, column=2, sticky="w")  # label mesaj sign
entry_msg_sign = tk.Entry(frame_ecdsa, width=30)  # entry mesaj sign
entry_msg_sign.grid(row=0, column=3)
entry_msg_sign.insert(0, "mesaj de test")  # exemplu

tk.Label(frame_ecdsa, text="k:").grid(row=1, column=0, sticky="w")  # label k sign
entry_k_sign = tk.Entry(frame_ecdsa, width=10)  # entry k sign
entry_k_sign.grid(row=1, column=1)
entry_k_sign.insert(0, "11")  # exemplu

tk.Label(frame_ecdsa, text="r:").grid(row=1, column=2, sticky="w")  # label r sign
entry_r_sign = tk.Entry(frame_ecdsa, width=15)  # entry r semnatura
entry_r_sign.grid(row=1, column=3)

tk.Label(frame_ecdsa, text="s:").grid(row=1, column=4, sticky="w")  # label s sign
entry_s_sign = tk.Entry(frame_ecdsa, width=15)  # entry s semnatura
entry_s_sign.grid(row=1, column=5)

btn_sign = tk.Button(frame_ecdsa, text="Semneaza", command=do_ecdsa_sign)  # buton semnare
btn_sign.grid(row=0, column=4, padx=5)


# zona pentru verificare ECDSA
tk.Label(frame_ecdsa, text="Qx:").grid(row=2, column=0, sticky="w")  # label Qx ver
entry_qx_ver = tk.Entry(frame_ecdsa, width=15)  # entry Qx ver
entry_qx_ver.grid(row=2, column=1)

tk.Label(frame_ecdsa, text="Qy:").grid(row=2, column=2, sticky="w")  # label Qy ver
entry_qy_ver = tk.Entry(frame_ecdsa, width=15)  # entry Qy ver
entry_qy_ver.grid(row=2, column=3)

tk.Label(frame_ecdsa, text="Mesaj verificare:").grid(row=3, column=0, sticky="w")  # label mesaj ver
entry_msg_ver = tk.Entry(frame_ecdsa, width=30)  # entry mesaj ver
entry_msg_ver.grid(row=3, column=1, columnspan=2)

tk.Label(frame_ecdsa, text="r:").grid(row=3, column=3, sticky="w")  # label r ver
entry_r_ver = tk.Entry(frame_ecdsa, width=15)  # entry r ver
entry_r_ver.grid(row=3, column=4)

tk.Label(frame_ecdsa, text="s:").grid(row=3, column=5, sticky="w")  # label s ver
entry_s_ver = tk.Entry(frame_ecdsa, width=15)  # entry s ver
entry_s_ver.grid(row=3, column=6)

btn_verify = tk.Button(frame_ecdsa, text="Verifica", command=do_ecdsa_verify)  # buton verificare
btn_verify.grid(row=2, column=4, padx=5)

text_ecdsa_result = tk.Text(frame_ecdsa, height=4, width=80, state="disabled")  # zona text rezultat ECDSA
text_ecdsa_result.grid(row=4, column=0, columnspan=7, pady=3)


# figura matplotlib si canvas
fig = Figure(figsize=(6, 5), dpi=100)  # cream figura
canvas = FigureCanvasTkAgg(fig, master=root)  # asociem figura cu tkinter
canvas_widget = canvas.get_tk_widget()  # obtinem widget-ul
canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True)  # plasam in fereastra


# pornim aplicatia
root.mainloop()  # bucla principala tkinter
