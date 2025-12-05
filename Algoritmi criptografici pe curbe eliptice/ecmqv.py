#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import sys  # importam sys pentru eventuale iesiri sau debugging


# =====================================================
# DEFINIRE CURBA ELIPTICA (p, a, b) SI PUNCTUL DE BAZA
# y^2 = x^3 + a*x + b (mod p)
# =====================================================

p = 211  # modul prim mic, folosit doar pentru exemplu educational
a = 0    # coeficient a al curbei
b = 7    # coeficient b al curbei

# punct la infinit, reprezentat prin None in acest cod
O = None  # O va reprezenta elementul neutru al grupului de puncte

# punct de baza G pe curba, cu ordinul n = 199
G = (3, 33)  # punctul de baza ales pe curba
n = 199      # ordinul punctului G; grupul generat de G are 199 elemente


# =====================================================
# FUNCTII PENTRU ARITMETICA MODULARA SI PE CURBA
# =====================================================

def mod_inv(x, m):
    """Invers multiplicativ modul m, folosind teorema lui Fermat deoarece m este prim."""
    # convertim x in intervalul [0, m-1]
    x = x % m  # reducem x modulo m
    # calculam inversul: x^(m-2) mod m (pentru m prim)
    inv = pow(x, m - 2, m)  # folosim pow cu exponent m-2
    print(f"mod_inv: cautam inversul lui {x} mod {m}, obtinem {inv}")  # afisam calculul
    return inv  # intoarcem inversul


def is_on_curve(P):
    """Verifica daca punctul P se afla pe curba."""
    if P is None:  # daca P este punctul la infinit
        return True  # este considerat pe curba
    x, y = P  # despachetam coordonatele
    # verificam ecuatia curbei: y^2 ?= x^3 + a*x + b (mod p)
    left = (y * y) % p  # calculam y^2 mod p
    right = (x * x * x + a * x + b) % p  # calculam x^3 + a*x + b mod p
    print(f"is_on_curve: verificam punctul {P}, y^2 mod p = {left}, x^3 + a*x + b mod p = {right}")  # afisam calculul
    return left == right  # intoarcem True daca egalitatea tine


def point_add(P, Q):
    """Adunare de puncte P + Q pe curba eliptica."""
    print(f"\npoint_add: calculam {P} + {Q}")  # afisam punctele care se aduna

    if P is None:  # daca P este punctul la infinit
        print("P este O, intoarcem Q")  # afisam cazul special
        return Q  # intoarcem Q
    if Q is None:  # daca Q este punctul la infinit
        print("Q este O, intoarcem P")  # afisam cazul special
        return P  # intoarcem P

    x1, y1 = P  # coordonatele lui P
    x2, y2 = Q  # coordonatele lui Q

    # daca x1 == x2 si y1 + y2 == 0 mod p, atunci P + Q = O
    if x1 == x2 and (y1 + y2) % p == 0:
        print("P si Q sunt puncte opuse, suma este O")  # afisam cazul de puncte opuse
        return O  # intoarcem punctul la infinit

    if P != Q:  # cazul adunarii de puncte distincte
        num = (y2 - y1) % p  # numaratorul pantei (y2 - y1)
        den = (x2 - x1) % p  # numitorul pantei (x2 - x1)
        print(f"puncte distincte: num = (y2 - y1) mod p = {num}, den = (x2 - x1) mod p = {den}")  # afisam num si den
        inv_den = mod_inv(den, p)  # calculam inversul modular al lui den
        lam = (num * inv_den) % p  # panta lam = num * inv_den mod p
        print(f"lam = num * inv_den mod p = {lam}")  # afisam lam
    else:  # cazul dublarii punctului P (P == Q)
        num = (3 * x1 * x1 + a) % p  # numaratorul pantei pentru dublare
        den = (2 * y1) % p  # numitorul pantei pentru dublare
        print(f"dublare: num = (3 * x1^2 + a) mod p = {num}, den = (2 * y1) mod p = {den}")  # afisam num si den
        inv_den = mod_inv(den, p)  # calculam inversul modular al lui den
        lam = (num * inv_den) % p  # panta lam
        print(f"lam = num * inv_den mod p = {lam}")  # afisam lam

    # calculam coordonatele rezultatului
    x3 = (lam * lam - x1 - x2) % p  # x3 = lam^2 - x1 - x2 mod p
    y3 = (lam * (x1 - x3) - y1) % p  # y3 = lam * (x1 - x3) - y1 mod p
    R = (x3, y3)  # noul punct
    print(f"Rezultat point_add: ({x3}, {y3})")  # afisam rezultatul

    # verificam ca punctul rezultat este pe curba
    if not is_on_curve(R):
        print("Eroare: punctul rezultat nu este pe curba!")  # afisam eroare daca apare
        sys.exit(1)  # oprim executia pentru siguranta

    return R  # intoarcem rezultatul


def scalar_mult(k, P):
    """Inmultire scalara k * P folosind algoritmul double-and-add."""
    print(f"\nscalar_mult: calculam {k} * {P}")  # afisam operatia de inmultire scalara

    if k % n == 0 or P is None:  # daca k este multiplu de n sau P este punctul la infinit
        print("k este multiplu de n sau P este O, intoarcem O")  # afisam cazul trivial
        return O  # intoarcem punctul la infinit

    k = k % n  # reducem k modulo n
    print(f"k redus modulo n = {k}")  # afisam k redus

    result = O  # initializam rezultatul cu O
    addend = P  # addend incepe ca P

    bit_index = 0  # index pentru afisarea bitilor
    while k > 0:  # cat timp k nu este zero
        print(f"bit {bit_index}: k = {k}")  # afisam valoarea curenta a lui k
        if k & 1:  # daca bitul curent al lui k este 1
            print(f"  bitul este 1, result = point_add({result}, {addend})")  # afisam operatia de adunare
            result = point_add(result, addend)  # adaugam addend la rezultat
        print(f"  dublam addend: addend = point_add({addend}, {addend})")  # afisam dublarea
        addend = point_add(addend, addend)  # dublam punctul addend
        k >>= 1  # deplasam k la dreapta cu un bit
        bit_index += 1  # incrementam indexul de bit

    print(f"Rezultat scalar_mult: {result}")  # afisam rezultatul final
    return result  # intoarcem rezultatul


# =====================================================
# FUNCTIE h(P) PENTRU ECMQV (SIMPLIFICATA)
# =====================================================

def h_func(P):
    """Functia h(P) pentru ECMQV (simplificata: folosim x_P mod n)."""
    if P is None:  # daca P este punctul la infinit
        return 0  # intoarcem 0
    x, y = P  # extragem coordonatele
    h_val = x % n  # luam x modulo n
    print(f"h_func: pentru punctul {P}, h = x mod n = {h_val}")  # afisam calculul
    return h_val  # intoarcem valoarea


# =====================================================
# ECMQV: CALCULUL UNEI PARTI (ALICE SAU BOB)
# =====================================================

def ecmqv_side(name, d_static, r_eph, Q_other, R_other, Q_self, R_self):
    """
    Calculeaza cheia comuna ECMQV pentru o parte (name) cu:
    - d_static: cheia privata statica
    - r_eph: cheia privata efemera
    - Q_other: cheia publica statica a celeilalte parti
    - R_other: cheia publica efemera a celeilalte parti
    - Q_self: cheia publica statica proprie
    - R_self: cheia publica efemera proprie
    """
    print(f"\n=== ECMQV pentru {name} ===")  # afisam sectiunea pentru aceasta parte

    # calculam h(R_self) si h(R_other)
    h_self = h_func(R_self)  # h(R_self)
    h_other = h_func(R_other)  # h(R_other)

    # calculam exponentul efectiv u = r_eph + h(R_self) * d_static mod n
    u = (r_eph + h_self * d_static) % n  # formula pentru u
    print(f"{name}: u = (r_eph + h_self * d_static) mod n = ({r_eph} + {h_self} * {d_static}) mod {n} = {u}")  # afisam calculul

    # calculam combinatia punctelor celuilalt: Q_other + h(R_other) * R_other
    print(f"{name}: calculam h_other * R_other")  # anuntam calculul
    hR_other = scalar_mult(h_other, R_other)  # h_other * R_other
    print(f"{name}: h_other * R_other = {hR_other}")  # afisam rezultatul

    print(f"{name}: calculam P_comb = Q_other + h_other * R_other")  # anuntam adunarea
    P_comb = point_add(Q_other, hR_other)  # Q_other + h(R_other)*R_other
    print(f"{name}: P_comb = {P_comb}")  # afisam combinatia

    # se calculeaza cheia comuna ca Z = u * P_comb
    print(f"{name}: calculam Z = u * P_comb")  # anuntam inmultirea scalara
    Z = scalar_mult(u, P_comb)  # cheia comuna sub forma de punct
    print(f"{name}: cheia comuna Z = {Z}")  # afisam cheia comuna

    return Z  # intoarcem cheia comuna


# =====================================================
# CRIPTARE / DECRIPTARE SIMPLA CU XOR DIN CHEIA COMUNA
# =====================================================

def derive_key_from_point(P):
    """Extrage o cheie simpla (un byte) din coordonata x a punctului P."""
    if P is None:  # daca P este punctul la infinit
        print("derive_key_from_point: P este O, intoarcem 0")  # afisam cazul special
        return 0  # intoarcem 0
    x, y = P  # extragem coordonatele
    key_byte = x % 256  # luam x modulo 256
    print(f"derive_key_from_point: P = {P}, cheia derivata = x mod 256 = {key_byte}")  # afisam calculul
    return key_byte  # intoarcem cheia


def xor_encrypt_decrypt(message_bytes, key_byte):
    """Cripteaza sau decripteaza prin XOR fiecare byte cu key_byte."""
    print(f"\nxor_encrypt_decrypt: key_byte = {key_byte}")  # afisam cheia
    result = bytearray()  # initializam un buffer de rezultat
    for i, b in enumerate(message_bytes):  # parcurgem fiecare byte din mesaj
        c = b ^ key_byte  # aplicam XOR intre byte si cheie
        print(f"pozitia {i}: {b} XOR {key_byte} = {c}")  # afisam calculul pentru fiecare byte
        result.append(c)  # adaugam rezultatul in buffer
    return bytes(result)  # intoarcem rezultatul ca bytes


# =====================================================
# PROGRAM PRINCIPAL
# =====================================================

if __name__ == "__main__":  # punctul de intrare in program
    print("=== Exemplu ECMQV pe curba eliptica mica (educational) ===")  # mesaj introductiv
    print("Curba: y^2 = x^3 + 0*x + 7 (mod 211), punct de baza G = (3, 33), ordin n = 199\n")  # descrierea curbei

    # -----------------------------
    # Introducem chei private de la tastatura
    # -----------------------------

    try:
        # cheia privata statica a lui Alice
        dA_input = input("Introdu cheia privata statica a lui Alice (intre 1 si 198, Enter pentru 5): ")  # citim input
        dA = int(dA_input) if dA_input.strip() != "" else 5  # daca e vida, folosim valoare implicita 5

        # cheia privata efemera a lui Alice
        rA_input = input("Introdu cheia privata efemera a lui Alice (intre 1 si 198, Enter pentru 15): ")  # citim input
        rA = int(rA_input) if rA_input.strip() != "" else 15  # valoare implicita 15

        # cheia privata statica a lui Bob
        dB_input = input("Introdu cheia privata statica a lui Bob (intre 1 si 198, Enter pentru 9): ")  # citim input
        dB = int(dB_input) if dB_input.strip() != "" else 9  # valoare implicita 9

        # cheia privata efemera a lui Bob
        rB_input = input("Introdu cheia privata efemera a lui Bob (intre 1 si 198, Enter pentru 20): ")  # citim input
        rB = int(rB_input) if rB_input.strip() != "" else 20  # valoare implicita 20

    except ValueError:
        print("Valoare invalida introdusa. Trebuie sa fie numar intreg.")  # mesaj de eroare
        sys.exit(1)  # iesim din program

    # normalizam cheile modulo n
    dA = dA % n  # reducem dA modulo n
    rA = rA % n  # reducem rA modulo n
    dB = dB % n  # reducem dB modulo n
    rB = rB % n  # reducem rB modulo n

    print(f"\nChei normalizate: dA = {dA}, rA = {rA}, dB = {dB}, rB = {rB}")  # afisam cheile normalizate

    # -----------------------------
    # Calculam cheile publice statice si efemere
    # -----------------------------

    print("\n=== Calcul chei publice pentru Alice ===")  # sectiune Alice
    QA = scalar_mult(dA, G)  # Q_A = dA * G
    print(f"Alice: Q_A = dA * G = {QA}")  # afisam cheia publica statica a lui Alice
    RA = scalar_mult(rA, G)  # R_A = rA * G
    print(f"Alice: R_A = rA * G = {RA}")  # afisam cheia publica efemera a lui Alice

    print("\n=== Calcul chei publice pentru Bob ===")  # sectiune Bob
    QB = scalar_mult(dB, G)  # Q_B = dB * G
    print(f"Bob: Q_B = dB * G = {QB}")  # afisam cheia publica statica a lui Bob
    RB = scalar_mult(rB, G)  # R_B = rB * G
    print(f"Bob: R_B = rB * G = {RB}")  # afisam cheia publica efemera a lui Bob

    # -----------------------------
    # ECMQV: ambele parti calculeaza cheia comuna
    # -----------------------------

    ZA = ecmqv_side("Alice", dA, rA, QB, RB, QA, RA)  # cheia comuna calculata de Alice
    ZB = ecmqv_side("Bob", dB, rB, QA, RA, QB, RB)    # cheia comuna calculata de Bob

    print(f"\nCheia comuna vazuta de Alice: {ZA}")  # afisam cheia comuna pentru Alice
    print(f"Cheia comuna vazuta de Bob:   {ZB}")    # afisam cheia comuna pentru Bob

    if ZA != ZB:  # verificam daca cheile coincid
        print("Eroare: cheile comune nu coincid. Verificati calculele sau parametrii.")  # mesaj de eroare
        sys.exit(1)  # oprim programul

    # -----------------------------
    # Derivam o cheie simetrica simpla din punctul comun
    # -----------------------------

    key_byte = derive_key_from_point(ZA)  # derivam un byte de cheie din coordonata x a punctului comun

    # -----------------------------
    # Introducem mesajul de la tastatura si criptam / decriptam
    # -----------------------------

    mesaj_text = input("\nIntrodu mesajul de criptat: ")  # citim mesajul in clar
    mesaj_bytes = mesaj_text.encode("utf-8")  # convertim mesajul in bytes UTF-8

    print("\n=== Criptare ===")  # sectiune criptare
    ciphertext = xor_encrypt_decrypt(mesaj_bytes, key_byte)  # criptam prin XOR
    print("Ciphertext (hex) =", ciphertext.hex())  # afisam ciphertext-ul in hex

    print("\n=== Decriptare ===")  # sectiune decriptare
    decrypted = xor_encrypt_decrypt(ciphertext, key_byte)  # decriptam prin XOR cu aceeasi cheie
    print("Mesaj decriptat =", decrypted.decode("utf-8", errors="replace"))  # afisam mesajul decriptat
