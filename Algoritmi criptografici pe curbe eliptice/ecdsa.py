#Autor: Marius Iulian Mihailescu, Dr.
#Afiliere: Facultatea de Inginerie si Informatica, Universitatea Spiru Haret
#Master: Securitatea Sistemelor Informatice si a Comunicatiilor 
#E-mail: m.mihailescu.mi@spiruhharet.ro

from cryptography.hazmat.primitives.asymmetric import ec  # import pentru algoritmi pe curbe eliptice
from cryptography.hazmat.primitives import serialization  # import pentru operatii de serializare chei
from cryptography.hazmat.primitives import hashes  # import pentru functii hash (ex: SHA256)
from cryptography.hazmat.backends import default_backend  # import pentru backend criptografic implicit


def load_private_key_from_input():
    # functie care incarca o cheie privata in format PEM citita de la tastatura
    print("Introdu cheia privata PEM (termina cu o linie goala):")  # mesaj pentru utilizator
    pem_lines = []  # lista in care se vor stoca liniile PEM
    while True:  # bucla pentru citirea liniilor
        line = input()  # citim o linie de la tastatura
        if line.strip() == "":  # daca linia este goala, oprim citirea
            break  # iesim din bucla
        pem_lines.append(line)  # adaugam linia in lista

    pem_data = "\n".join(pem_lines).encode()  # unim liniile intr-un singur string si encodam in bytes
    private_key = serialization.load_pem_private_key(  # incarcam cheia privata din bytes PEM
        pem_data,  # datele PEM
        password=None,  # nu folosim parola pentru cheie
        backend=default_backend()  # backend criptografic implicit
    )
    return private_key  # returnam obiectul de cheie privata


def load_public_key_from_input():
    # functie care incarca o cheie publica in format PEM citita de la tastatura
    print("Introdu cheia publica PEM (termina cu o linie goala):")  # mesaj pentru utilizator
    pem_lines = []  # lista pentru stocarea liniilor PEM
    while True:  # bucla pentru citirea liniilor
        line = input()  # citim o linie de la tastatura
        if line.strip() == "":  # daca linia este goala, oprim citirea
            break  # iesim din bucla
        pem_lines.append(line)  # adaugam linia citita in lista

    pem_data = "\n".join(pem_lines).encode()  # unim liniile intr-un string si encodam in bytes
    public_key = serialization.load_pem_public_key(  # incarcam cheia publica din bytes PEM
        pem_data,  # datele PEM
        backend=default_backend()  # backend criptografic implicit
    )
    return public_key  # returnam obiectul de cheie publica


def generate_keys():
    # functie care genereaza o pereche de chei EC si le afiseaza in format PEM
    private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())  # generam o cheie privata pe curba SECP256R1
    public_key = private_key.public_key()  # obtinem cheia publica corespunzatoare

    pem_private = private_key.private_bytes(  # serializam cheia privata in format PEM
        encoding=serialization.Encoding.PEM,  # setam encoding PEM
        format=serialization.PrivateFormat.PKCS8,  # folosim formatul PKCS8
        encryption_algorithm=serialization.NoEncryption()  # fara criptarea cheii private
    )

    pem_public = public_key.public_bytes(  # serializam cheia publica in format PEM
        encoding=serialization.Encoding.PEM,  # setam encoding PEM
        format=serialization.PublicFormat.SubjectPublicKeyInfo  # format standard pentru chei publice
    )

    print("\nCheia privata PEM:\n")  # mesaj pentru afisarea cheii private
    print(pem_private.decode())  # afisam cheia privata ca string

    print("Cheia publica PEM:\n")  # mesaj pentru afisarea cheii publice
    print(pem_public.decode())  # afisam cheia publica ca string


def ecdh_shared_secret():
    # functie care calculeaza secretul comun ECDH
    print("\n--- Introdu cheia ta privata in format PEM ---")  # mesaj pentru utilizator
    private_key = load_private_key_from_input()  # incarcam cheia privata de la tastatura

    print("\n--- Introdu cheia publica a celeilalte parti in format PEM ---")  # mesaj pentru cheia publica a partenerului
    peer_public_key = load_public_key_from_input()  # incarcam cheia publica a celeilalte parti

    shared_secret = private_key.exchange(ec.ECDH(), peer_public_key)  # calculam secretul comun folosind ECDH

    print("\nSecretul comun (hex):")  # mesaj pentru afisarea secretului comun
    print(shared_secret.hex())  # afisam secretul comun in format hexadecimal


def ecdsa_sign():
    # functie care semneaza un mesaj folosind ECDSA
    print("\n--- Introdu cheia privata PEM pentru semnare ---")  # mesaj pentru utilizator
    private_key = load_private_key_from_input()  # incarcam cheia privata pentru semnare

    message = input("\nIntrodu mesajul care va fi semnat: ")  # citim mesajul de la tastatura
    message_bytes = message.encode()  # convertim mesajul in bytes

    signature = private_key.sign(  # generam semnatura ECDSA
        message_bytes,  # mesajul in bytes
        ec.ECDSA(hashes.SHA256())  # specificam algoritmul ECDSA cu SHA256
    )

    print("\nSemnatura (hex):")  # mesaj pentru afisarea semnaturii
    print(signature.hex())  # afisam semnatura in format hexadecimal


def ecdsa_verify():
    # functie care verifica o semnatura ECDSA
    print("\n--- Introdu cheia publica PEM pentru verificare ---")  # mesaj pentru utilizator
    public_key = load_public_key_from_input()  # incarcam cheia publica pentru verificare

    message = input("\nIntrodu mesajul original: ")  # citim mesajul original
    message_bytes = message.encode()  # convertim mesajul in bytes

    signature_hex = input("\nIntrodu semnatura in format hex: ")  # citim semnatura in format hex de la tastatura
    try:  # bloc try pentru a prinde eventuale erori la verificare
        signature_bytes = bytes.fromhex(signature_hex)  # convertim semnatura din hex in bytes
    except ValueError:  # daca hexul nu este valid
        print("Semnatura nu este un sir hex valid!")  # mesaj de eroare
        return  # iesim din functie

    try:  # incercam sa verificam semnatura
        public_key.verify(  # apelam metoda de verificare
            signature_bytes,  # semnatura in bytes
            message_bytes,  # mesajul in bytes
            ec.ECDSA(hashes.SHA256())  # folosim ECDSA cu SHA256
        )
        print("\nSemnatura este VALIDA.")  # mesaj in caz de verificare reusita
    except Exception:  # prindem orice exceptie aparuta la verificare
        print("\nSemnatura este INVALIDA.")  # mesaj in caz de esec al verificarii


# Program principal
def main():
    # functie principala care afiseaza meniul si gestioneaza optiunile
    print("Alege operatia:")  # mesaj pentru utilizator
    print("1 - Genereaza un set de chei EC (pentru ECDH / ECDSA)")  # optiune pentru generare chei
    print("2 - Calculeaza secret comun ECDH")  # optiune pentru ECDH
    print("3 - Semneaza mesaj cu ECDSA")  # optiune pentru semnare ECDSA
    print("4 - Verifica semnatura ECDSA")  # optiune pentru verificare ECDSA

    choice = input("Optiune: ")  # citim optiunea de la tastatura

    if choice == "1":  # verificam daca utilizatorul a ales optiunea 1
        generate_keys()  # apelam functia de generare chei
    elif choice == "2":  # verificam daca optiunea este 2
        ecdh_shared_secret()  # apelam functia de calcul ECDH
    elif choice == "3":  # verificam daca optiunea este 3
        ecdsa_sign()  # apelam functia de semnare ECDSA
    elif choice == "4":  # verificam daca optiunea este 4
        ecdsa_verify()  # apelam functia de verificare ECDSA
    else:  # daca optiunea nu este valida
        print("Optiune invalida!")  # afisam mesaj de eroare


if __name__ == "__main__":  # verificam daca scriptul este rulat direct
    main()  # apelam functia principala
