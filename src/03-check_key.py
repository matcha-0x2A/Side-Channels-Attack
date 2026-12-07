import numpy as np
import scipy.io
from Crypto.Cipher import AES

def verify_key(key_hex):
    # Charger les textes clairs et chiffrés
    pti = scipy.io.loadmat('./data/PTI.mat')['PTI']
    cto = scipy.io.loadmat('./data/CTO.mat')['CTO']
    
    # Convertir la clé proprement
    key = bytes.fromhex(key_hex)

    # Vérifier chaque paire de texte
    for i in range(len(pti)):
        pti_bytes = pti[i].astype(np.uint8).tobytes()
        cto_bytes = cto[i].astype(np.uint8).tobytes()

        if len(pti_bytes) != 16 or len(cto_bytes) != 16:
            print(f"Erreur : PTI[{i}] ou CTO[{i}] n'a pas 16 octets")
            return False
        
        cipher = AES.new(key, AES.MODE_ECB)
        encrypted = cipher.encrypt(pti_bytes)

        if encrypted != cto_bytes:
            print(f"Clé incorrecte pour la paire {i}, details: {encrypted.hex()} != {cto_bytes.hex()}") 
            return False
    
    return True


# Utilisation
key = "4c 8c df 23 b5 c9 06 f7 90 57 ec 71 84 19 3a 67"

result = verify_key(key)
print("Clé correcte" if result else "Clé incorrecte")
