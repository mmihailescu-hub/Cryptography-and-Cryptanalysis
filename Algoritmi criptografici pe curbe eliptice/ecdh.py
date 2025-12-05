#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

from cryptography.hazmat.primitives.asymmetric import ec  # import pentru curta eliptica
from cryptography.hazmat.primitives import serialization  # import pentru serializarea cheilor
from cryptography.hazmat.backends import default_backend  # backend default pentru operatiuni criptografice

# Functie care citeste o cheie privata de la tastatura si o incarca
def load_private_key_from_input():
    print("Introdu cheia privata PEM (end cu o linie goala):")  # instructiuni pentru utilizator
    pem_lines = []  # lista in care stocam liniile citite
    while True:  # citim pana la linie goala
        line = input()  # citire linie
        if line.strip() == "":  # daca linia e goala, iesim
            break
        pem_lines.append(line)  # adaugam linia in lista

    pem_data = "\n".join(pem_lines).encode()  # convertim in string PEM complet si il encodam
    private_key = serialization.load_pem_private_key(  # incarcam cheia privata
        pem_data,
        password=None,  # nu folosim parola
        backend=default_backend()  # specificam backendul
    )
    return private_key  # returnam cheia privata


# Functie care citeste o cheie publica de la tastatura si o incarca
def load_public_key_from_input():
    print("Introdu cheia publica PEM (end cu o linie goala):")  # instructiuni pentru utilizator
    pem_lines = []  # lista in care stocam liniile citite
    while True:  # citim pana la linie goala
        line = input()  # citire linie
        if line.strip() == "":  # daca linia e goala, iesim
            break
        pem_lines.append(line)  # adaugam linia in lista

    pem_data = "\n".join(pem_lines).encode()  # convertim in string PEM complet si il encodam
    public_key = serialization.load_pem_public_key(  # incarcam cheia publica
        pem_data,
        backend=default_backend()  # backend default
    )
    return public_key  # returnam cheia publica


# Program principal
print("Alege operatia:")  # optiuni pentru utilizator
print("1 - Genereaza un set de chei ECDH")  # generare chei
print("2 - Calculeaza secret comun ECDH")  # calcul secret comun

choice = input("Optiune: ")  # citim optiunea utilizatorului

if choice == "1":  # daca utilizatorul vrea generare de chei
    private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())  # generam o cheie privata ECDH
    public_key = private_key.public_key()  # extragem cheia publica din cheia privata

    pem_private = private_key.private_bytes(  # serializam cheia privata
        encoding=serialization.Encoding.PEM,  # folosim format PEM
        format=serialization.PrivateFormat.PKCS8,  # format PKCS8
        encryption_algorithm=serialization.NoEncryption()  # fara parola
    )

    pem_public = public_key.public_bytes(  # serializam cheia publica
        encoding=serialization.Encoding.PEM,  # format PEM
        format=serialization.PublicFormat.SubjectPublicKeyInfo  # format standard
    )

    print("\nCheia privata PEM:\n")  # afisam cheia privata
    print(pem_private.decode())  # printam string PEM

    print("Cheia publica PEM:\n")  # afisam cheia publica
    print(pem_public.decode())  # printam string PEM

elif choice == "2":  # daca utilizatorul vrea calcul de secret comun
    print("\n--- Introdu cheia privata a ta ---")  # mesaj pentru cheia privata
    private_key = load_private_key_from_input()  # incarcam cheia privata

    print("\n--- Introdu cheia publica a celeilalte părti ---")  # mesaj pentru cheia publica
    peer_public_key = load_public_key_from_input()  # incarcam cheia publica a celuilalt

    shared_secret = private_key.exchange(ec.ECDH(), peer_public_key)  # calculam secretul comun

    print("\nSecretul comun (hex):")  # afisam secretul comun
    print(shared_secret.hex())  # afisam in format hex

else:  # daca optiunea e invalida
    print("Optiune invalidă!")  # mesaj de eroare
