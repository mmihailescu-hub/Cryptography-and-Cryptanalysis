#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import hashlib  # importam modulul hashlib pentru functia hash SHA256

# Functie care citeste un numar intreg de la tastatura, acceptand si format hex cu prefix 0x
def read_int(prompt):
    print(prompt, end="")  # afisam mesajul de prompt fara newline suplimentar
    s = input().strip()  # citim linia de la tastatura si eliminam spatiile
    return int(s, 0)  # convertim sirul in int, baza automata (10 sau 16 daca incepe cu 0x)


# Functie care citeste parametrii curbei eliptice
def read_curve_parameters():
    print("\nIntrodu parametrii curbei eliptice:")  # mesaj pentru utilizator
    p = read_int("p (modulul prim): ")  # citim p, modulul campului
    a = read_int("a (coeficientul a): ")  # citim coeficientul a
    b = read_int("b (coeficientul b): ")  # citim coeficientul b
    Gx = read_int("Gx (coordonata x a punctului generator G): ")  # citim coordonata x a lui G
    Gy = read_int("Gy (coordonata y a punctului generator G): ")  # citim coordonata y a lui G
    n = read_int("n (ordinul punctului generator G): ")  # citim ordinul n al lui G
    G = (Gx, Gy)  # construim tuplul pentru punctul generator
    return p, a, b, G, n  # returnam parametrii curbei si punctul generator


# Functie pentru invers modular folosind algoritmul lui Euclid extins
def modinv(k, p):
    k = k % p  # reducem k modulo p pentru siguranta
    if k == 0:  # daca k este 0 nu are invers
        raise ZeroDivisionError("Nu exista invers modular pentru 0")  # aruncam eroare
    # Initializam variabilele pentru algoritmul extins
    s, old_s = 0, 1  # coeficientii pentru k
    t, old_t = 1, 0  # coeficientii pentru p
    r, old_r = p, k  # resturile curente
    while r != 0:  # repetam pana cand restul devine 0
        q = old_r // r  # calculam catul impartirii
        old_r, r = r, old_r - q * r  # actualizam resturile
        old_s, s = s, old_s - q * s  # actualizam coeficientii pentru k
        old_t, t = t, old_t - q * t  # actualizam coeficientii pentru p
    # La final old_r este gcd, old_s este inversul lui k modulo p daca gcd este 1
    if old_r != 1:  # verificam daca gcd este 1
        raise ValueError("k nu are invers modular modulo p")  # aruncam eroare daca nu este invertibil
    return old_s % p  # returnam inversul modular pozitiv


# Functie care verifica daca un punct se afla pe curba eliptica
def is_on_curve(point, p, a, b):
    if point is None:  # daca punctul este None, reprezinta punctul la infinit
        return True  # punctul la infinit este considerat pe curba
    x, y = point  # despachetam coordonatele punctului
    return (y * y - (x * x * x + a * x + b)) % p == 0  # verificam ecuatia curbei y^2 = x^3 + a x + b (mod p)


# Functie pentru adunarea a doua puncte pe curba eliptica
def point_add(P, Q, p, a):
    if P is None:  # daca P este punctul la infinit
        return Q  # rezultatul este Q
    if Q is None:  # daca Q este punctul la infinit
        return P  # rezultatul este P

    x1, y1 = P  # extragem coordonatele punctului P
    x2, y2 = Q  # extragem coordonatele punctului Q

    if x1 == x2 and (y1 + y2) % p == 0:  # daca P si Q sunt opuse pe curba
        return None  # rezultatul este punctul la infinit

    if P == Q:  # daca facem dublarea punctului P
        num = (3 * x1 * x1 + a) % p  # calculam numaratorul pantei (3 x1^2 + a)
        den = (2 * y1) % p  # calculam numitorul pantei (2 y1)
    else:  # cazul P diferit de Q
        num = (y2 - y1) % p  # numaratorul pantei (y2 - y1)
        den = (x2 - x1) % p  # numitorul pantei (x2 - x1)

    inv_den = modinv(den, p)  # calculam inversul modular al numitorului
    lam = (num * inv_den) % p  # calculam panta lam = num / den modulo p

    x3 = (lam * lam - x1 - x2) % p  # calculam coordonata x a rezultatului
    y3 = (lam * (x1 - x3) - y1) % p  # calculam coordonata y a rezultatului

    return (x3, y3)  # returnam punctul rezultat


# Functie pentru inmultirea unui punct cu un scalar folosind algoritmul double-and-add
def scalar_mult(k, P, p, a):
    if k % p == 0 or P is None:  # daca scalarul este multiplu de p sau punctul este la infinit
        return None  # rezultatul este punctul la infinit
    if k < 0:  # daca scalarul este negativ
        # -P = (x, -y mod p)
        x, y = P  # extragem coordonatele punctului
        return scalar_mult(-k, (x, (-y) % p), p, a)  # calculam k negativ folosind -P

    result = None  # initializam rezultatul cu punctul la infinit
    addend = P  # addend este punctul curent care va fi adaugat

    while k > 0:  # parcurgem toate biturile lui k
        if k & 1:  # daca bitul curent este 1
            result = point_add(result, addend, p, a)  # adaugam addend la rezultat
        addend = point_add(addend, addend, p, a)  # dublam punctul addend
        k >>= 1  # trecem la urmatorul bit al lui k prin shiftare la dreapta

    return result  # returnam punctul rezultat al inmultirii cu scalar


# Functie pentru realizarea ECDH intre doua parti
def ecdh():
    print("\n=== ECDH (Elliptic Curve Diffie–Hellman) ===")  # titlu pentru sectiunea ECDH
    p, a, b, G, n = read_curve_parameters()  # citim parametrii curbei si punctul generator

    print("\nIntrodu cheia privata a partii A:")  # cerem cheia privata a partii A
    da = read_int("d_A (int): ")  # citim cheia privata d_A ca intreg

    print("\nIntrodu cheia privata a partii B:")  # cerem cheia privata a partii B
    db = read_int("d_B (int): ")  # citim cheia privata d_B ca intreg

    # Calculam cheile publice
    PA = scalar_mult(da, G, p, a)  # calculam cheia publica a partii A: P_A = d_A * G
    PB = scalar_mult(db, G, p, a)  # calculam cheia publica a partii B: P_B = d_B * G

    print("\nCheia publica a partii A (P_A):")  # afisam mesaj pentru P_A
    print("P_A.x =", PA[0])  # afisam coordonata x a lui P_A
    print("P_A.y =", PA[1])  # afisam coordonata y a lui P_A

    print("\nCheia publica a partii B (P_B):")  # afisam mesaj pentru P_B
    print("P_B.x =", PB[0])  # afisam coordonata x a lui P_B
    print("P_B.y =", PB[1])  # afisam coordonata y a lui P_B

    # Calculam secretul comun din perspectiva lui A
    S_A = scalar_mult(da, PB, p, a)  # S_A = d_A * P_B
    # Calculam secretul comun din perspectiva lui B
    S_B = scalar_mult(db, PA, p, a)  # S_B = d_B * P_A

    print("\nSecretul comun calculat de A (S_A):")  # afisam secretul comun S_A
    print("S_A.x =", S_A[0])  # afisam coordonata x a lui S_A
    print("S_A.y =", S_A[1])  # afisam coordonata y a lui S_A

    print("\nSecretul comun calculat de B (S_B):")  # afisam secretul comun S_B
    print("S_B.x =", S_B[0])  # afisam coordonata x a lui S_B
    print("S_B.y =", S_B[1])  # afisam coordonata y a lui S_B

    # In mod corect, S_A si S_B trebuie sa fie identice
    if S_A == S_B:  # verificam egalitatea punctelor
        print("\nECDH reusit: S_A si S_B sunt egale.")  # mesaj de succes
    else:
        print("\nECDH esuat: S_A si S_B sunt diferite.")  # mesaj de eroare


# Functie care calculeaza hash-ul unui mesaj si il intoarce ca int
def hash_message_to_int(message):
    message_bytes = message.encode()  # convertim mesajul din string in bytes
    h = hashlib.sha256(message_bytes).digest()  # calculam hash SHA256 al mesajului
    z = int.from_bytes(h, byteorder="big")  # convertim hash-ul din bytes in intreg
    return z  # returnam valoarea int a hash-ului


# Functie pentru semnare ECDSA
def ecdsa_sign():
    print("\n=== ECDSA semnare ===")  # titlu pentru sectiunea de semnare
    p, a, b, G, n = read_curve_parameters()  # citim parametrii curbei si punctul generator

    print("\nIntrodu cheia privata d:")  # cerem cheia privata
    d = read_int("d (int): ")  # citim cheia privata d

    message = input("\nIntrodu mesajul care va fi semnat: ")  # citim mesajul ca string
    z = hash_message_to_int(message)  # calculam hash-ul mesajului ca int

    print("\nIntrodu k (numar aleator relativ prim cu n):")  # cerem k efemer
    k = read_int("k (int): ")  # citim factorul efemer k

    k = k % n  # reducem k modulo n pentru siguranta
    if k == 0:  # daca k este 0, nu este valid
        print("k nu poate fi 0.")  # afisam mesaj de eroare
        return  # iesim din functie

    # Calculam punctul R = k * G
    R = scalar_mult(k, G, p, a)  # inmultim k cu punctul G
    if R is None:  # verificam daca rezultatul este punctul la infinit
        print("Calculul k * G a dat punctul la infinit. Alege alt k.")  # mesaj de eroare
        return  # iesim din functie

    Rx, Ry = R  # extragem coordonatele punctului R
    r = Rx % n  # calculam r = Rx mod n

    if r == 0:  # daca r este 0, semnatura nu este valida
        print("r a iesit 0. Alege alt k.")  # afisam mesaj de eroare
        return  # iesim din functie

    try:
        k_inv = modinv(k, n)  # calculam inversul modular al lui k modulo n
    except Exception as e:  # in caz de eroare
        print("Nu s-a putut calcula inversul modular al lui k:", e)  # afisam eroare
        return  # iesim din functie

    s = (k_inv * (z + r * d)) % n  # calculam s = k_inv * (z + r * d) mod n

    if s == 0:  # daca s este 0, semnatura nu este valida
        print("s a iesit 0. Alege alt k.")  # afisam mesaj de eroare
        return  # iesim din functie

    print("\nSemnatura ECDSA este perechea (r, s):")  # afisam mesaj pentru semnatura
    print("r =", r)  # afisam componenta r
    print("s =", s)  # afisam componenta s


# Functie pentru verificare ECDSA
def ecdsa_verify():
    print("\n=== ECDSA verificare ===")  # titlu pentru sectiunea de verificare
    p, a, b, G, n = read_curve_parameters()  # citim parametrii curbei si punctul generator

    print("\nIntrodu cheia publica Q (punctul pe curba):")  # cerem cheia publica Q
    Qx = read_int("Qx: ")  # citim coordonata x a cheii publice
    Qy = read_int("Qy: ")  # citim coordonata y a cheii publice
    Q = (Qx, Qy)  # construim tuplul pentru cheia publica

    if not is_on_curve(Q, p, a, b):  # verificam daca Q se afla pe curba
        print("Cheia publica Q nu este pe curba specificata.")  # afisam mesaj de eroare
        return  # iesim din functie

    message = input("\nIntrodu mesajul original: ")  # citim mesajul original
    z = hash_message_to_int(message)  # calculam hash-ul mesajului ca int

    print("\nIntrodu semnatura (r, s):")  # cerem valorile r si s
    r = read_int("r: ")  # citim r
    s = read_int("s: ")  # citim s

    # Verificam conditiile de baza pentru r si s
    if r <= 0 or r >= n or s <= 0 or s >= n:  # verificam daca r si s sunt in intervalul corect
        print("Semnatura invalida: r sau s nu sunt in intervalul (0, n).")  # mesaj de eroare
        return  # iesim din functie

    try:
        w = modinv(s, n)  # calculam w = s^{-1} mod n
    except Exception as e:  # prindem eventualele erori
        print("Nu s-a putut calcula inversul lui s:", e)  # afisam eroare
        return  # iesim din functie

    u1 = (z * w) % n  # calculam u1 = z * w mod n
    u2 = (r * w) % n  # calculam u2 = r * w mod n

    # Calculam punctul X = u1 * G + u2 * Q
    X1 = scalar_mult(u1, G, p, a)  # calculam u1 * G
    X2 = scalar_mult(u2, Q, p, a)  # calculam u2 * Q
    X = point_add(X1, X2, p, a)  # X = X1 + X2

    if X is None:  # daca X este punctul la infinit
        print("Semnatura invalida: punctul rezultat este la infinit.")  # afisam mesaj de eroare
        return  # iesim din functie

    xX, yX = X  # extragem coordonatele punctului X
    v = xX % n  # calculam v = xX mod n

    if v == r:  # verificam daca v este egal cu r
        print("Semnatura este VALIDA.")  # semnatura este corecta
    else:
        print("Semnatura este INVALIDA.")  # semnatura nu este corecta


# Functia principala cu meniu
def main():
    while True:  # bucla pentru meniu repetitiv
        print("\n=== Meniu principal ===")  # titlu meniu
        print("1 - ECDH (calcul chei publice si secret comun)")  # optiune ECDH
        print("2 - ECDSA semnare")  # optiune semnare ECDSA
        print("3 - ECDSA verificare")  # optiune verificare ECDSA
        print("0 - Iesire")  # optiune iesire

        choice = input("Alege optiunea: ").strip()  # citim optiunea utilizatorului

        if choice == "1":  # daca a ales ECDH
            ecdh()  # apelam functia ecdh
        elif choice == "2":  # daca a ales semnare ECDSA
            ecdsa_sign()  # apelam functia de semnare
        elif choice == "3":  # daca a ales verificare ECDSA
            ecdsa_verify()  # apelam functia de verificare
        elif choice == "0":  # daca a ales iesire
            print("La revedere!")  # mesaj de iesire
            break  # iesim din bucla
        else:
            print("Optiune invalida.")  # mesaj in cazul unei optiuni necunoscute


# Punctul de intrare in program
if __name__ == "__main__":  # verificam daca scriptul este rulat direct
    main()  # apelam functia principala
