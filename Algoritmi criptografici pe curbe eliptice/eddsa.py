#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

import hashlib  # importam hashlib pentru functia de hash SHA-512
import secrets  # importam secrets pentru generare de numere aleatoare criptografice



# Parametri EdDSA
L = 2**252 + 27742317777372353535851937790883648493  # ordinul subgrupului (din Ed25519, dar aici folosit ca numar mare)
B = 1  # generatorul grupului Z_L (punctul de baza)


# Functii ajutatoare (helpers)

def H(data: bytes) -> bytes:  # functie hash SHA-512
    return hashlib.sha512(data).digest()  # intoarce 64 bytes de hash


def int_to_bytes(x: int, length: int) -> bytes:  # conversie int -> bytes
    return x.to_bytes(length, byteorder="little")  # reprezentare little-endian


def bytes_to_int(b: bytes) -> int:  # conversie bytes -> int
    return int.from_bytes(b, byteorder="little")  # conversie little-endian



# Operatii in grupul Z_L
def group_add(P: int, Q: int) -> int:  # adunare in grup
    return (P + Q) % L  # adunare modulo L


def group_scalar_mult(k: int, P: int) -> int:  # inmultire scalar * punct
    return (k * P) % L  # inmultire modulo L


def encode_point(P: int) -> bytes:  # codificare punct -> bytes
    return int_to_bytes(P, 32)  # reprezentare pe 32 bytes


def decode_point(b: bytes) -> int:  # decodificare bytes -> punct
    return bytes_to_int(b) % L  # conversie modulo L


# Generare chei cu afisare pasi
def generate_keypair_with_steps(seed: bytes) -> tuple[bytes, bytes]:
    print("\n=== GENERARE CHEI ===")
    print("Seed introdus:", seed.hex())

    h = H(seed)  # hash seed
    print("H(seed) =", h.hex())

    a = bytes_to_int(h[:32]) % L  # parte determinist secret
    print("a = partea inferioara din H(seed) mod L")
    print("a =", a)

    A = group_scalar_mult(a, B)  # cheia publica
    print("A = a * B =", A)

    A_bytes = encode_point(A)  # codificare cheie publica
    print("Cheie publica A (hex):", A_bytes.hex())

    return seed, A_bytes



# Semnare cu afisare pasi
def eddsa_sign_with_steps(sk: bytes, message: bytes) -> bytes:
    print("\n=== SEMNARE ===")
    print("Mesaj:", message.decode())

    h = H(sk)  # hash seed
    a = bytes_to_int(h[:32]) % L  # componenta secreta
    prefix = h[32:]  # prefix pentru r

    print("H(seed) =", h.hex())
    print("a (secreta) =", a)
    print("prefix =", prefix.hex())

    # r = H(prefix || mesaj) mod L
    r = bytes_to_int(H(prefix + message)) % L
    print("r = H(prefix || mesaj) mod L =", r)

    # R = r * B
    R = group_scalar_mult(r, B)
    R_bytes = encode_point(R)
    print("R = r * B =", R)
    print("R (hex) =", R_bytes.hex())

    # A = cheia publica derivata
    A = group_scalar_mult(a, B)
    A_bytes = encode_point(A)

    # k = H(R || A || mesaj) mod L
    k = bytes_to_int(H(R_bytes + A_bytes + message)) % L
    print("k = H(R || A || mesaj) mod L =", k)

    # S = (r + k * a) mod L
    S = (r + k * a) % L
    S_bytes = int_to_bytes(S, 32)
    print("S = r + k * a mod L =", S)
    print("S (hex) =", S_bytes.hex())

    signature = R_bytes + S_bytes
    print("Semnatura finala (R||S) =", signature.hex())

    return signature



# Verificare cu afisare pasi
def eddsa_verify_with_steps(pk: bytes, message: bytes, signature: bytes) -> bool:
    print("\n=== VERIFICARE SEMNATURA ===")

    R_bytes = signature[:32]
    S_bytes = signature[32:]

    R = decode_point(R_bytes)
    S = bytes_to_int(S_bytes)

    print("R extras =", R)
    print("S extras =", S)

    A = decode_point(pk)
    print("Cheie publica A =", A)

    # k' = H(R || A || mesaj)
    k = bytes_to_int(H(R_bytes + pk + message)) % L
    print("k = H(R || A || mesaj) mod L =", k)

    left = group_scalar_mult(S, B)
    right = group_add(R, group_scalar_mult(k, A))

    print("Stanga  = S * B =", left)
    print("Dreapta = R + k * A =", right)

    ok = left == right
    print("Semnatura este valida?" , ok)
    return ok



# PROGRAM PRINCIPAL
# introducem seed-ul in hex
seed_hex = input("Introdu seed-ul in hex (32 bytes) sau apasa Enter pentru random: ")

if seed_hex.strip() == "":
    seed = secrets.token_bytes(32)  # generam seed random
else:
    seed = bytes.fromhex(seed_hex)  # convertim din hex

# generam cheile
sk, pk = generate_keypair_with_steps(seed)

# introducem mesajul
msg = input("\nIntrodu mesajul de semnat: ").encode()

# semnam mesajul
signature = eddsa_sign_with_steps(sk, msg)

# verificam semnatura
eddsa_verify_with_steps(pk, msg, signature)
