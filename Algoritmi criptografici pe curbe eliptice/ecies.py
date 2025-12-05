#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import sys  # importam modulul sys pentru iesiri si tratarea erorilor
import hashlib  # importam hashlib pentru functii de hash (SHA-256)


# =====================================================
# DEFINIRE CURBA ELIPTICA (p, a, b) SI PUNCTUL DE BAZA
# y^2 = x^3 + a*x + b (mod p)
# =====================================================

p = 211  # definim modulul prim p, un numar mic pentru exemplu educational
a = 0    # coeficientul a din ecuatia curbei
b = 7    # coeficientul b din ecuatia curbei

O = None  # definim punctul la infinit O ca None in Python, element neutru al grupului

G = (3, 33)  # definim punctul de baza G de pe curba
n = 199      # definim ordinul aproximativ al lui G (pentru exemplu)


# =====================================================
# FUNCTII ARITMETICA MODULARA SI PE CURBA
# =====================================================

def mod_inv(x, m):  # functie pentru invers modular: calculeaza x^(-1) mod m
    x = x % m  # reducem x modulo m ca sa fie in intervalul [0, m-1]
    inv = pow(x, m - 2, m)  # folosim teorema lui Fermat: x^(m-2) mod m este inversul pentru m prim
    print(f"mod_inv: inversul lui {x} mod {m} este {inv}")  # afisam calculul de invers
    return inv  # intoarcem inversul calculat


def is_on_curve(P):  # functie care verifica daca un punct P este pe curba eliptica
    if P is None:  # daca P este punctul la infinit
        return True  # consideram ca punctul la infinit este pe curba
    x, y = P  # extragem coordonatele x si y ale punctului P
    left = (y * y) % p  # calculam membrul stang: y^2 mod p
    right = (x * x * x + a * x + b) % p  # calculam membrul drept: x^3 + a*x + b mod p
    print(f"is_on_curve: P = {P}, y^2 mod p = {left}, x^3 + a*x + b mod p = {right}")  # afisam cele doua valori pentru verificare
    return left == right  # intoarcem True daca egalitatea tine, altfel False


def point_add(P, Q):  # functie pentru adunarea a doua puncte P si Q pe curba
    print(f"\npoint_add: calculam {P} + {Q}")  # afisam operatia de adunare

    if P is None:  # verificam daca P este punctul la infinit
        print("P este O, intoarcem Q")  # afisam cazul special
        return Q  # intoarcem Q
    if Q is None:  # verificam daca Q este punctul la infinit
        print("Q este O, intoarcem P")  # afisam cazul special
        return P  # intoarcem P

    x1, y1 = P  # extragem coordonatele lui P
    x2, y2 = Q  # extragem coordonatele lui Q

    if x1 == x2 and (y1 + y2) % p == 0:  # verificam daca P si Q sunt puncte opuse (y1 = -y2)
        print("P si Q sunt puncte opuse, suma este O")  # afisam cazul de puncte opuse
        return O  # intoarcem punctul la infinit

    if P != Q:  # cazul cand P si Q sunt puncte distincte
        num = (y2 - y1) % p  # calculam numaratorul pantei: y2 - y1 mod p
        den = (x2 - x1) % p  # calculam numitorul pantei: x2 - x1 mod p
        print(f"puncte distincte: num = (y2 - y1) mod p = {num}, den = (x2 - x1) mod p = {den}")  # afisam num si den
        inv_den = mod_inv(den, p)  # calculam inversul modular al lui den
        lam = (num * inv_den) % p  # calculam panta lam = num * inv_den mod p
        print(f"lam = num * inv_den mod p = {lam}")  # afisam panta lam
    else:  # cazul P == Q, adica dublare de punct
        num = (3 * x1 * x1 + a) % p  # numaratorul pentru dublare: 3*x1^2 + a mod p
        den = (2 * y1) % p  # numitorul pentru dublare: 2*y1 mod p
        print(f"dublare: num = (3 * x1^2 + a) mod p = {num}, den = (2 * y1) mod p = {den}")  # afisam num si den
        inv_den = mod_inv(den, p)  # calculam inversul modular al lui den
        lam = (num * inv_den) % p  # calculam panta lam
        print(f"lam = num * inv_den mod p = {lam}")  # afisam panta lam

    x3 = (lam * lam - x1 - x2) % p  # calculam coordonata x3 = lam^2 - x1 - x2 mod p
    y3 = (lam * (x1 - x3) - y1) % p  # calculam coordonata y3 = lam*(x1 - x3) - y1 mod p
    R = (x3, y3)  # formam punctul rezultat R = (x3, y3)
    print(f"Rezultat point_add: R = {R}")  # afisam punctul rezultat

    if not is_on_curve(R):  # verificam daca punctul rezultat este pe curba
        print("Eroare: punctul rezultat nu este pe curba!")  # afisam mesaj de eroare daca nu este
        sys.exit(1)  # oprim programul deoarece ar indica o eroare in calcule

    return R  # intoarcem punctul rezultat


def scalar_mult(k, P):  # functie pentru inmultire scalara k * P (double-and-add)
    print(f"\nscalar_mult: calculam {k} * {P}")  # afisam operatia de inmultire

    if P is None or k % n == 0:  # verificam daca P este O sau k este multiplu de n
        print("k este multiplu de n sau P este O, intoarcem O")  # afisam cazul trivial
        return O  # intoarcem punctul la infinit

    k = k % n  # reducem k modulo n
    print(f"k redus modulo n = {k}")  # afisam k redus

    result = O  # initializam rezultatul cu punctul la infinit
    addend = P  # initializam addend cu P

    bit_index = 0  # index pentru bitii lui k (pentru afisare)
    while k > 0:  # cat timp k nu este zero
        print(f"bit {bit_index}: k = {k}")  # afisam valoarea curenta a lui k
        if k & 1:  # daca ultimul bit al lui k este 1
            print(f"  bitul este 1, result = point_add({result}, {addend})")  # afisam ca adaugam addend la result
            result = point_add(result, addend)  # actualizam result = result + addend
        print(f"  dublam addend: addend = point_add({addend}, {addend})")  # afisam ca dublam addend
        addend = point_add(addend, addend)  # actualizam addend = 2 * addend
        k >>= 1  # deplasam k la dreapta cu un bit (impartire la 2)
        bit_index += 1  # incrementam indexul de bit

    print(f"Rezultat scalar_mult: {result}")  # afisam rezultatul final al inmultirii scalare
    return result  # intoarcem rezultatul


# =====================================================
# KDF (KEY DERIVATION FUNCTION) PENTRU ECIES
# =====================================================

def kdf_from_point(P, length):  # functie care deriva un sir de bytes cheie dintr-un punct P
    if P is None:  # daca P este punctul la infinit
        print("kdf_from_point: P este O, cheie de zeros")  # afisam mesaj ca folosim zeros
        return bytes([0] * length)  # intoarcem un sir de zeros

    x, y = P  # extragem coordonatele x si y
    print(f"\nkdf_from_point: punctul P = {P}")  # afisam punctul P
    print(f"kdf_from_point: x = {x}, y = {y}")  # afisam x si y

    x_bytes = x.to_bytes(32, byteorder="big")  # convertim x in 32 de bytes big-endian
    print(f"kdf_from_point: x in bytes (hex) = {x_bytes.hex()}")  # afisam reprezentarea hex a lui x_bytes

    hash_bytes = hashlib.sha256(x_bytes).digest()  # calculam SHA-256 peste x_bytes
    print(f"kdf_from_point: SHA-256(x_bytes) = {hash_bytes.hex()}")  # afisam hash-ul in hex

    key_material = bytearray()  # initializam un buffer pentru materialul de cheie
    current = hash_bytes  # initializam current cu hash-ul obtinut

    while len(key_material) < length:  # cat timp nu avem destui bytes pentru cheie
        key_material.extend(current)  # adaugam current in key_material
        print(f"kdf_from_point: extindem key_material cu {current.hex()}")  # afisam ce extindem
        current = hashlib.sha256(current).digest()  # recalculam current ca SHA-256(current)
        print(f"kdf_from_point: recalculam current = SHA-256(current) = {current.hex()}")  # afisam noul current

    key = bytes(key_material[:length])  # taiem la lungimea ceruta
    print(f"kdf_from_point: cheie finala (hex) = {key.hex()}")  # afisam cheia finala in hex
    return key  # intoarcem cheia


# =====================================================
# CRIPTARE / DECRIPTARE XOR CU CHEIA ECIES
# =====================================================

def xor_encrypt_decrypt(message_bytes, key_bytes):  # functie de criptare/decriptare XOR
    print("\nxor_encrypt_decrypt: incepem operatia XOR")  # afisam inceputul operatiei
    print(f"Mesaj (hex) = {message_bytes.hex()}")  # afisam mesajul in hex
    print(f"Cheie  (hex) = {key_bytes.hex()}")  # afisam cheia in hex
    result = bytearray()  # initializam un buffer pentru rezultat
    for i, b in enumerate(message_bytes):  # parcurgem fiecare byte din mesaj
        k = key_bytes[i]  # luam byte-ul de cheie corespunzator pozitiei i
        c = b ^ k  # aplicam XOR intre byte-ul mesajului si byte-ul cheii
        print(f"pozitia {i}: {b} XOR {k} = {c}")  # afisam calculul pentru pozitia curenta
        result.append(c)  # adaugam rezultatul in buffer
    return bytes(result)  # intoarcem rezultatul ca bytes


# =====================================================
# ECIES - PARTEA DE CRIPTARE
# =====================================================

def ecies_encrypt(public_key_B, message_bytes, k_eph):  # functie de criptare ECIES
    print("\n=== ECIES - CRIPTARE ===")  # afisam sectiunea de criptare

    print(f"Cheia publica a destinatarului B = {public_key_B}")  # afisam cheia publica a lui Bob
    print(f"Cheia privata efemera k_eph = {k_eph}")  # afisam cheia privata efemera

    R = scalar_mult(k_eph, G)  # calculam cheia publica efemera R = k_eph * G
    print(f"Punct efemer R = k_eph * G = {R}")  # afisam punctul efemer R

    Z = scalar_mult(k_eph, public_key_B)  # calculam punctul comun Z = k_eph * B
    print(f"Punct comun Z = k_eph * B = {Z}")  # afisam punctul comun Z

    key_bytes = kdf_from_point(Z, len(message_bytes))  # derivam cheia simetrica din Z cu lungimea mesajului
    ciphertext = xor_encrypt_decrypt(message_bytes, key_bytes)  # criptam mesajul prin XOR cu cheia derivata

    R_bytes = f"{R[0]}:{R[1]}".encode("utf-8")  # codificam R ca string "x:y" si apoi in bytes (pentru demonstratie)
    print(f"Punctul R codificat ca string 'x:y' = {R_bytes.decode()}")  # afisam reprezentarea lui R in string

    print(f"Ciphertext (hex) = {ciphertext.hex()}")  # afisam ciphertext in hex

    return R, ciphertext  # intoarcem punctul efemer R si ciphertext-ul


# =====================================================
# ECIES - PARTEA DE DECRIPTARE
# =====================================================

def ecies_decrypt(private_key_b, R, ciphertext):  # functie de decriptare ECIES
    print("\n=== ECIES - DECRIPTARE ===")  # afisam sectiunea de decriptare

    print(f"Cheia privata a destinatarului b = {private_key_b}")  # afisam cheia privata a lui Bob
    print(f"Punct efemer R primit = {R}")  # afisam punctul efemer R primit

    Z = scalar_mult(private_key_b, R)  # calculam punctul comun Z = b * R
    print(f"Punct comun Z = b * R = {Z}")  # afisam punctul comun Z

    key_bytes = kdf_from_point(Z, len(ciphertext))  # derivam cheia simetrica din Z
    plaintext = xor_encrypt_decrypt(ciphertext, key_bytes)  # decriptam ciphertext prin XOR cu cheia derivata

    print(f"Plaintext decriptat (hex) = {plaintext.hex()}")  # afisam plaintext in hex
    return plaintext  # intoarcem plaintext-ul


# =====================================================
# PROGRAM PRINCIPAL
# =====================================================

if __name__ == "__main__":  # verificam daca scriptul este rulat direct
    print("=== Exemplu ECIES pe curba eliptica mica (educational) ===")  # afisam titlul programului
    print("Curba: y^2 = x^3 + 0*x + 7 (mod 211), punct de baza G = (3, 33), ordin aproximativ n = 199\n")  # afisam descrierea curbei

    try:  # incepem blocul try pentru a captura erorile de conversie
        b_input = input("Introdu cheia privata a lui Bob (intre 1 si 198, Enter pentru 7): ")  # cerem cheia privata a lui Bob
        b = int(b_input) if b_input.strip() != "" else 7  # daca utilizatorul introduce ceva, convertim la int, altfel folosim 7

        k_input = input("Introdu cheia privata efemera a lui Alice (intre 1 si 198, Enter pentru 13): ")  # cerem cheia efemera
        k_eph = int(k_input) if k_input.strip() != "" else 13  # convertim sau folosim valoare implicita 13

    except ValueError:  # daca conversia la int esueaza
        print("Eroare: trebuie sa introduci numere intregi.")  # afisam mesaj de eroare
        sys.exit(1)  # iesim din program

    b = b % n  # normalizam cheia privata a lui Bob modulo n
    k_eph = k_eph % n  # normalizam cheia efemera modulo n

    print(f"\nChei normalizate: b (Bob) = {b}, k_eph (efemera Alice) = {k_eph}")  # afisam cheile normalizate

    print("\n=== Calcul cheie publica Bob ===")  # afisam sectiunea de calcul pentru cheia publica a lui Bob
    B_point = scalar_mult(b, G)  # calculam cheia publica a lui Bob: B = b * G
    print(f"Bob: cheia publica B = b * G = {B_point}")  # afisam cheia publica a lui Bob

    if not is_on_curve(B_point):  # verificam daca cheia publica este pe curba
        print("Eroare: cheia publica B nu este pe curba!")  # afisam mesaj de eroare
        sys.exit(1)  # iesim din program

    mesaj_text = input("\nIntrodu mesajul de criptat: ")  # cerem mesajul in clar de la tastatura
    mesaj_bytes = mesaj_text.encode("utf-8")  # convertim mesajul in bytes folosind codarea UTF-8

    R_point, ciphertext = ecies_encrypt(B_point, mesaj_bytes, k_eph)  # apelam functia de criptare ECIES

    plaintext_decrypted = ecies_decrypt(b, R_point, ciphertext)  # apelam functia de decriptare ECIES

    try:  # incercam sa decodam plaintext-ul ca UTF-8
        text_decriptat = plaintext_decrypted.decode("utf-8")  # decodam bytes in string
    except UnicodeDecodeError:  # daca decodarea esueaza
        text_decriptat = "<nu se poate decoda UTF-8>"  # folosim un mesaj generic

    print(f"\nMesaj initial:   {mesaj_text}")  # afisam mesajul initial
    print(f"Mesaj decriptat: {text_decriptat}")  # afisam mesajul decriptat
