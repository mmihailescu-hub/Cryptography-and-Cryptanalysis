#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro


import hashlib  # importam modulul hashlib pentru functii hash (de exemplu SHA256)

# Parametrii standard ai curbei secp256k1
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F  # modulul p al campului finit
A = 0  # coeficientul a al curbei pentru secp256k1
B = 7  # coeficientul b al curbei pentru secp256k1

GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798  # coordonata x a punctului generator G
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8  # coordonata y a punctului generator G
G = (GX, GY)  # punctul generator G ca tuplu (x, y)

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141  # ordinul n al punctului G (numarul de puncte generate de G)
H = 1  # cofactorul curbei secp256k1 (nu il folosim direct, dar il definim pentru completitudine)


# Functie care citeste un numar intreg de la tastatura, acceptand si format hex (0x...)
def read_int(prompt):
    print(prompt, end="")  # afisam mesajul de prompt fara newline suplimentar
    s = input().strip()  # citim linia de la tastatura si eliminam spatiile de la capete
    return int(s, 0)  # convertim sirul in int, baza automata (10 sau 16 daca incepe cu 0x)


# Functie pentru invers modular folosind algoritmul lui Euclid extins
def modinv(k, m):
    k = k % m  # reducem k modulo m pentru siguranta
    if k == 0:  # daca k este 0, nu are invers modulo m
        raise ZeroDivisionError("Nu exista invers modular pentru 0")  # aruncam eroare explicita

    # Initializam variabilele pentru algoritmul extins al lui Euclid
    s, old_s = 0, 1  # coeficientii s si old_s pentru k
    t, old_t = 1, 0  # coeficientii t si old_t pentru m
    r, old_r = m, k  # resturile r si old_r

    while r != 0:  # continuam pana cand restul r devine 0
        q = old_r // r  # calculam catul q al impartirii old_r / r
        old_r, r = r, old_r - q * r  # actualizam resturile
        old_s, s = s, old_s - q * s  # actualizam coeficientii pentru k
        old_t, t = t, old_t - q * t  # actualizam coeficientii pentru m

    # La acest punct old_r este gcd(k, m), iar old_s este inversul lui k modulo m daca gcd este 1
    if old_r != 1:  # daca gcd nu este 1, inversul nu exista
        raise ValueError("k nu are invers modular modulo m")  # aruncam eroare
    return old_s % m  # returnam inversul modular pozitiv


# Functie care verifica daca un punct apartine curbei eliptice secp256k1
def is_on_curve(point):
    if point is None:  # daca punctul este None, reprezinta punctul la infinit
        return True  # punctul la infinit este considerat pe curba
    x, y = point  # extragem coordonatele x si y ale punctului
    left = (y * y) % P  # calculam partea stanga y^2 modulo P
    right = (x * x * x + A * x + B) % P  # calculam partea dreapta x^3 + A x + B modulo P
    return left == right  # returnam True daca egalitatea curbei este satisfacuta


# Functie pentru adunarea a doua puncte P si Q pe curba
def point_add(P1, P2):
    if P1 is None:  # daca P1 este punctul la infinit
        return P2  # rezultatul este P2
    if P2 is None:  # daca P2 este punctul la infinit
        return P1  # rezultatul este P1

    x1, y1 = P1  # extragem coordonatele punctului P1
    x2, y2 = P2  # extragem coordonatele punctului P2

    if x1 == x2 and (y1 + y2) % P == 0:  # daca punctele sunt opuse (P2 = -P1)
        return None  # rezultatul este punctul la infinit

    if P1 == P2:  # cazul de dublare a punctului P1
        num = (3 * x1 * x1 + A) % P  # numaratorul pantei lam = (3 x1^2 + A)
        den = (2 * y1) % P  # numitorul pantei lam = (2 y1)
    else:  # cazul de adunare a doua puncte diferite
        num = (y2 - y1) % P  # numaratorul pantei lam = (y2 - y1)
        den = (x2 - x1) % P  # numitorul pantei lam = (x2 - x1)

    inv_den = modinv(den, P)  # calculam inversul modular al numitorului
    lam = (num * inv_den) % P  # calculam panta lam = num * inv_den modulo P

    x3 = (lam * lam - x1 - x2) % P  # calculam coordonata x a rezultatului
    y3 = (lam * (x1 - x3) - y1) % P  # calculam coordonata y a rezultatului

    return (x3, y3)  # returnam punctul rezultat al adunarii


# Functie pentru inmultirea unui punct P cu un scalar k folosind algoritmul double-and-add
def scalar_mult(k, P1):
    if k % N == 0 or P1 is None:  # daca scalarul este multiplu de N sau punctul este la infinit
        return None  # rezultatul este punctul la infinit
    if k < 0:  # daca scalarul este negativ
        x, y = P1  # extragem coordonatele punctului
        P_neg = (x, (-y) % P)  # calculam punctul opus -P1
        return scalar_mult(-k, P_neg)  # apelam recursiv cu scalar pozitiv si punctul opus

    result = None  # initializam rezultatul cu punctul la infinit
    addend = P1  # addend este punctul curent care va fi adaugat

    while k > 0:  # parcurgem bitii scalarului k
        if k & 1:  # daca bitul curent este 1
            result = point_add(result, addend)  # adaugam addend la rezultat
        addend = point_add(addend, addend)  # dublam punctul addend
        k >>= 1  # trecem la urmatorul bit prin shiftare la dreapta

    return result  # returnam punctul obtinut dupa inmultirea cu scalar


# Functie care calculeaza hash-ul unui mesaj si il converteste la int
def hash_message_to_int(message):
    message_bytes = message.encode()  # convertim mesajul din string in bytes
    h = hashlib.sha256(message_bytes).digest()  # calculam hash-ul SHA256 al mesajului
    z = int.from_bytes(h, byteorder="big")  # convertim hash-ul din bytes in intreg
    return z  # returnam valoarea int a hash-ului


# Functie ECDH pe curba secp256k1
def ecdh():
    print("\n=== ECDH pe curba secp256k1 ===")  # titlu pentru sectiunea ECDH
    print("Folosim parametrii standard ai curbei secp256k1.")  # mesaj informativ pentru utilizator

    print("\nIntrodu cheia privata a partii A (d_A):")  # cerem cheia privata a partii A
    da = read_int("d_A (int sau 0x...): ")  # citim cheia privata d_A de la tastatura

    print("\nIntrodu cheia privata a partii B (d_B):")  # cerem cheia privata a partii B
    db = read_int("d_B (int sau 0x...): ")  # citim cheia privata d_B de la tastatura

    PA = scalar_mult(da, G)  # calculam cheia publica a partii A: P_A = d_A * G
    PB = scalar_mult(db, G)  # calculam cheia publica a partii B: P_B = d_B * G

    if not is_on_curve(PA) or not is_on_curve(PB):  # verificam daca punctele publice sunt pe curba
        print("Eroare: cheile publice generate nu sunt pe curba.")  # mesaj de eroare
        return  # iesim din functie

    print("\nCheia publica a partii A (P_A):")  # afisam cheia publica a lui A
    print("P_A.x =", hex(PA[0]))  # afisam coordonata x in format hex
    print("P_A.y =", hex(PA[1]))  # afisam coordonata y in format hex

    print("\nCheia publica a partii B (P_B):")  # afisam cheia publica a lui B
    print("P_B.x =", hex(PB[0]))  # afisam coordonata x in format hex
    print("P_B.y =", hex(PB[1]))  # afisam coordonata y in format hex

    S_A = scalar_mult(da, PB)  # calculam secretul comun din perspectiva lui A: S_A = d_A * P_B
    S_B = scalar_mult(db, PA)  # calculam secretul comun din perspectiva lui B: S_B = d_B * P_A

    print("\nSecretul comun calculat de A (S_A):")  # afisam secretul comun S_A
    print("S_A.x =", hex(S_A[0]))  # afisam coordonata x in format hex
    print("S_A.y =", hex(S_A[1]))  # afisam coordonata y in format hex

    print("\nSecretul comun calculat de B (S_B):")  # afisam secretul comun S_B
    print("S_B.x =", hex(S_B[0]))  # afisam coordonata x in format hex
    print("S_B.y =", hex(S_B[1]))  # afisam coordonata y in format hex

    if S_A == S_B:  # verificam daca punctele se potrivesc
        print("\nECDH reusit: S_A si S_B sunt egale.")  # mesaj de succes
    else:
        print("\nECDH esuat: S_A si S_B sunt diferite.")  # mesaj de esec


# Functie pentru semnare ECDSA pe curba secp256k1
def ecdsa_sign():
    print("\n=== ECDSA semnare pe secp256k1 ===")  # titlu pentru sectiunea de semnare
    print("Folosim hash SHA256 pentru mesaj.")  # mesaj informativ

    print("\nIntrodu cheia privata d:")  # cerem cheia privata pentru semnare
    d = read_int("d (int sau 0x...): ")  # citim cheia privata d

    if d <= 0 or d >= N:  # verificam daca d este in intervalul valid (0, N)
        print("Cheia privata d trebuie sa fie in intervalul (0, N).")  # mesaj de eroare
        return  # iesim din functie

    message = input("\nIntrodu mesajul care va fi semnat: ")  # citim mesajul ca string
    z = hash_message_to_int(message)  # calculam hash-ul mesajului ca intreg

    print("\nIntrodu k (numar aleator relativ prim cu N):")  # cerem k efemer
    k = read_int("k (int sau 0x...): ")  # citim k de la tastatura

    k = k % N  # reducem k modulo N
    if k == 0:  # daca k este 0, nu este valid
        print("k nu poate fi 0.")  # mesaj de eroare
        return  # iesim din functie

    R = scalar_mult(k, G)  # calculam punctul R = k * G
    if R is None:  # verificam daca R este punctul la infinit
        print("Calculul k * G a dat punctul la infinit. Alege alt k.")  # mesaj de eroare
        return  # iesim din functie

    Rx, Ry = R  # extragem coordonatele punctului R
    r = Rx % N  # calculam r = Rx mod N

    if r == 0:  # r nu are voie sa fie 0 in semnatura
        print("r a iesit 0. Alege alt k.")  # mesaj de eroare
        return  # iesim din functie

    try:
        k_inv = modinv(k, N)  # calculam inversul modular al lui k modulo N
    except Exception as e:  # prindem erorile posibile
        print("Nu s-a putut calcula inversul modular al lui k:", e)  # afisam mesaj de eroare
        return  # iesim din functie

    s = (k_inv * (z + r * d)) % N  # calculam s = k_inv * (z + r * d) mod N

    if s == 0:  # s nu are voie sa fie 0 in semnatura
        print("s a iesit 0. Alege alt k.")  # mesaj de eroare
        return  # iesim din functie

    print("\nSemnatura ECDSA este perechea (r, s):")  # afisam rezultatul semnaturii
    print("r =", hex(r))  # afisam r in format hex
    print("s =", hex(s))  # afisam s in format hex


# Functie pentru verificare ECDSA pe curba secp256k1
def ecdsa_verify():
    print("\n=== ECDSA verificare pe secp256k1 ===")  # titlu pentru sectiunea de verificare

    print("\nIntrodu cheia publica Q (punct pe curba):")  # cerem cheia publica
    Qx = read_int("Qx (int sau 0x...): ")  # citim coordonata x a cheii publice
    Qy = read_int("Qy (int sau 0x...): ")  # citim coordonata y a cheii publice
    Q = (Qx, Qy)  # construim tuplul pentru cheia publica

    if not is_on_curve(Q):  # verificam daca cheia publica este pe curba
        print("Cheia publica Q nu este pe curba secp256k1.")  # mesaj de eroare
        return  # iesim din functie

    message = input("\nIntrodu mesajul original: ")  # citim mesajul original
    z = hash_message_to_int(message)  # calculam hash-ul mesajului ca intreg

    print("\nIntrodu semnatura (r, s):")  # cerem componenta r si s a semnaturii
    r = read_int("r (int sau 0x...): ")  # citim r
    s = read_int("s (int sau 0x...): ")  # citim s

    if r <= 0 or r >= N or s <= 0 or s >= N:  # verificam daca r si s sunt in intervalul corect
        print("Semnatura invalida: r sau s nu sunt in intervalul (0, N).")  # mesaj de eroare
        return  # iesim din functie

    try:
        w = modinv(s, N)  # calculam w = s^{-1} mod N
    except Exception as e:  # prindem eventualele erori
        print("Nu s-a putut calcula inversul lui s:", e)  # afisam eroarea
        return  # iesim din functie

    u1 = (z * w) % N  # calculam u1 = z * w mod N
    u2 = (r * w) % N  # calculam u2 = r * w mod N

    X1 = scalar_mult(u1, G)  # calculam X1 = u1 * G
    X2 = scalar_mult(u2, Q)  # calculam X2 = u2 * Q
    X = point_add(X1, X2)  # calculam X = X1 + X2

    if X is None:  # daca X este punctul la infinit
        print("Semnatura invalida: punctul rezultat este la infinit.")  # afisam mesaj de eroare
        return  # iesim din functie

    xX, yX = X  # extragem coordonatele punctului X
    v = xX % N  # calculam v = xX mod N

    if v == r:  # verificam conditia finala v == r
        print("Semnatura este VALIDA.")  # semnatura este corecta
    else:
        print("Semnatura este INVALIDA.")  # semnatura nu este corecta


# Functie auxiliara: genereaza cheia publica dintr-o cheie privata d
def derive_public_key():
    print("\n=== Generare cheie publica din d pe secp256k1 ===")  # titlu pentru sectiune
    d = read_int("Introdu cheia privata d (int sau 0x...): ")  # citim cheia privata d
    if d <= 0 or d >= N:  # verificam daca d este in intervalul valid
        print("Cheia privata d trebuie sa fie in intervalul (0, N).")  # mesaj de eroare
        return  # iesim din functie
    Q = scalar_mult(d, G)  # calculam cheia publica Q = d * G
    if not is_on_curve(Q):  # verificam daca Q este pe curba
        print("Eroare: cheia publica nu este pe curba.")  # mesaj de eroare
        return  # iesim din functie
    print("\nCheia publica Q este:")  # afisam cheia publica
    print("Qx =", hex(Q[0]))  # afisam coordonata x in format hex
    print("Qy =", hex(Q[1]))  # afisam coordonata y in format hex


# Functia principala cu meniu
def main():
    while True:  # bucla infinita pentru meniu
        print("\n=== Meniu principal (secp256k1) ===")  # titlu meniu
        print("1 - ECDH (calcul chei publice si secret comun)")  # optiune ECDH
        print("2 - ECDSA semnare")  # optiune pentru semnare ECDSA
        print("3 - ECDSA verificare")  # optiune pentru verificare ECDSA
        print("4 - Generare cheie publica din d")  # optiune pentru derivare cheie publica
        print("0 - Iesire")  # optiune de iesire din program

        choice = input("Alege optiunea: ").strip()  # citim optiunea de la tastatura

        if choice == "1":  # verificam daca optiunea este 1
            ecdh()  # apelam functia ECDH
        elif choice == "2":  # verificam daca optiunea este 2
            ecdsa_sign()  # apelam functia de semnare ECDSA
        elif choice == "3":  # verificam daca optiunea este 3
            ecdsa_verify()  # apelam functia de verificare ECDSA
        elif choice == "4":  # verificam daca optiunea este 4
            derive_public_key()  # apelam functia de derivare cheie publica
        elif choice == "0":  # verificam daca optiunea este 0
            print("La revedere!")  # afisam mesaj de iesire
            break  # iesim din bucla si din program
        else:
            print("Optiune invalida.")  # mesaj in cazul unei optiuni necunoscute


# Punctul de intrare in program
if __name__ == "__main__":  # verificam daca scriptul este rulat direct
    main()  # apelam functia principala
