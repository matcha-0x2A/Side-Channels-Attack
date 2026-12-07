# Challenge Side-Channels

Mathieu Chambon   
Enzo Collot

*ISEN Toulon – M1 Cybersécurité*

----

## 1. Correlation Side-Channel Analysis 

Ci-dessous, nous détaillons notre approche pour résoudre le challenge en suivant les étapes demandées, accompagnée du script Python utilisé pour l’attaque. Elle repose sur le modèle de distance de Hamming, particulièrement adapté aux attaques par canaux auxiliaires sur les implémentations matérielles. Ce modèle est efficace car la consommation électrique et le rayonnement électromagnétique d'un circuit FPGA sont directement proportionnels au nombre de bits qui changent d'état (transitions 0→1 ou 1→0) lors des opérations cryptographiques. En calculant la distance de Hamming entre la valeur intermédiaire ciblée et une valeur de référence, nous pouvons établir une corrélation entre nos prédictions théoriques et les fuites mesurées sur le circuit.

### Étape 1 : Comprendre les données

Nous avons chargé les traces issues du relevés de rayonnement électromagnétique (EM) depuis le fichier Traces.mat avec scipy.io.loadmat(). Chaque trace contient 10 000 points, et nous disposons de 2000 traces. En traçant quelques courbes avec matplotlib.pyplot.plot(), nous avons observé des motifs répétitifs, avec des pics significatifs entre t=2000 et t=7000, correspondant au chiffrement AES. Pour optimiser l’analyse, nous avons réduit la fenêtre temporelle à [7000:7001], les résultats sont identiques à une plage situées entre 7000 et 7500 et plus. Pour nous cette plage contient des variations EM liées au calcul de la dernière S-Box.


### Étape 2 : Lister les points d’attaque possibles

Nous avons analysé les fichiers PTI.mat (textes clairs) et CTO.mat (textes chiffrés) pour identifier les points d’attaque. 

L'attaque sur le dernier tour est possible car nous avons accès au texte chiffré via CTO.mat, nous pouvons remonter en arrière pour faire des hypothèses sur la clé de ronde K10. Nous avons choisi la sortie des S-Boxes inversées au dernier tour (round 10), car cette étape dépend directement de la clé de ronde K10 et subit une transformation non linéaire prévisible via la S-Box inverse et le positionnement en partant de la fin (7000) nous as semblé le plus naturel.

L’implémentation séquentielle des S-Boxes simplifie l’isolation de chaque octet. Le décalage dû à ShiftRows a été pris en compte avec la fonction shift_rows_id() pour aligner les indices.


### Étape 3 : Calcul de la matrice V (valeurs intermédiaires hypothétiques)

Pour chaque octet de la clé (0 à 15), nous avons calculé les valeurs intermédiaires hypothétiques ( V ) en supposant 256 valeurs possibles par octet (0x00 à 0xFF). 

```python

hw = hamming_distance(sbox_inverse[cto[i][target_key_byte_index] ^ key_guess], 
                      cto[i][shift_rows_id(target_key_byte_index)])
```

Ici, shift_rows_id() ajuste l’indice pour refléter l’opération ShiftRows du dernier tour.

### Étape 4 : Calcul de la matrice H (consommation hypothétique)

Nous avons modélisé la consommation EM avec la distance de Hamming, qui mesure le nombre de bits modifiés entre deux états. 

Pour chaque valeur intermédiaire ( V[i][j] ), nous calculons :
H[i][j]=HammingDistance(V[i][j],C[i])H[i][j] = HammingDistance(V[i][j], C[i])H[i][j] = HammingDistance(V[i][j], C[i])

où ( C[i] ) est la valeur chiffrée après ShiftRows. La fonction hamming_distance() effectue ce calcul bit à bit avec bin(a ^ b).count("1"). La matrice H est construite dynamiquement dans la boucle :

```python
hamming_distances.append(hw)
hamming_distances = np.array(hamming_distances)
```

### Étape 5 : Corrélation

Nous avons calculé la corrélation de Pearson entre les consommations hypothétiques (matrice H) et les traces EM réelles avec scipy.stats.pearsonr(). Pour chaque hypothèse de clé et chaque point temporel, nous obtenons un coefficient de corrélation. La valeur maximale (en absolu) indique la clé correcte :
```python

for trace_index in range(traces.shape[1]):
    corr, _ = pearsonr(hamming_distances, traces[:, trace_index])
    correlations.append(corr)
max_correlations[key_guess] = max(abs(np.array(correlations)))
best_key_byte = np.argmax(max_correlations)
```

> Le résultat pour les 16 octets donne :   
> **Clé K10 :**  3c 47 40 01 40 d6 80 92 4d 38 00 b9 25 fb 78 b0

### Étape 6 : Retrouver la clé maître
La clé récupérée est K10, la clé de ronde du dernier tour. Pour obtenir la clé maître K0, nous devons inverser le Key Schedule de l’AES-128. 

```python
(venv) ➜  projet aeskeyschedule --round 10 3c47400140d680924d3800b925fb78b0
 0: 4c8cdf23b5c906f79057ec7184193a67
 1: 990c5a7c2cc55c8bbc92b0fa388b8a9d
 2: a672047b8ab758f03625e80a0eae6297
 3: 46d88cd0cc6fd420fa4a3c2af4e45ebd
 4: 2780f66febef224f11a51e65e54140d8
 5: b48997b65f66b5f94ec3ab9cab82eb44
 6: 87608cd4d806392d96c592b13d4779f5
 7: 67d66af3bfd053de2915c16f1452b89a
 8: e7bad209586a81d7717f40b8652df822
 9: 24fb41447c91c0930dee802b68c37809
10: 3c47400140d680924d3800b925fb78b0
```
> Le résultat pour la clé maitre donne :   
> **Clé K0 :**  4c 8c df 23 b5 c9 06 f7 90 57 ec 71 84 19 3a 67


### Questions bonus

**Barre de progression :** Avoir script python, utilisation de curses.

**Nombre minimal de courbes :** En testant avec des sous-ensembles de traces (par ex. 610 au lieu de 2000), la corrélation est suffisante pour K10, en deca la clé est *incorrect*.

**Intervalle des S-Boxes :** Les 16 S-Boxes séquentielles couvrent t=2000 à t=7000 (environ 312 points par S-Box).

**Temps de calcul :** Mesuré avec 610 courbes et une fenetre de (7000 à 7001
), inférieur à 2 secondes. 

**Key Schedule :** Implémenté dans le code.

**Autres distingueurs :** La différence de moyennes (np.mean()) donne des pics moins nets que Pearson et Mutual Information Analysis (MIA) n'a pas été implémenté.

## 2. Code Source

### Recherche de la clé

```python
import numpy as np
import scipy.io
from scipy.stats import pearsonr
import curses
import time
from typing import List
from functools import reduce

# Constantes AES
sbox = [
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16
]
sbox_inverse = [sbox.index(x) for x in range(256)]
rcon = [x.to_bytes(4, 'little') for x in [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36]]

# Fonctions utilitaires
def hamming_distance(a, b):
    """Calcule la distance de Hamming"""
    return bin(a ^ b).count("1")

def hamming_weight(x):
    return bin(x).count("1")

def shift_rows_id(id):
    """Applique l'opération ShiftRows sur un identifiant (0-15) et retourne le nouvel id."""
    mapping = {
        0: 0,  1: 5,  2: 10, 3: 15,
        4: 4,  5: 9,  6: 14, 7: 3,
        8: 8,  9: 13, 10: 2, 11: 7,
        12: 12, 13: 1, 14: 6, 15: 11
    }
    return mapping.get(id, None)


def xor_bytes(*arg: bytes) -> bytes:
    """Effectue un XOR sur plusieurs séquences de bytes de même longueur."""
    assert len({len(x) for x in arg}) == 1  # Tous les arguments doivent avoir la même longueur
    xor_fun = lambda x, y: x ^ y
    return bytes(reduce(xor_fun, byt3s) for byt3s in zip(*arg))

def rot_word(word: bytes) -> bytes:
    """Applique la transformation RotWord (rotation à gauche) sur un mot de 4 octets."""
    assert len(word) == 4
    return bytes(word[(i + 1) % 4] for i in range(4))

def sub_word(word: bytes) -> bytes:
    """Applique la S-Box AES à chaque octet d'un mot de 4 octets."""
    assert len(word) == 4
    return bytes(sbox[w] for w in word)


def inverse_key_schedule(round_key: bytes, rounds: int = 10) -> bytes:
    """
    Inverse le Key Schedule AES-128 pour retrouver la clé maître K0 à partir de K10.
    :param round_key: Clé de ronde (K10) sous forme de bytes (16 octets).
    :param rounds: Nombre de tours (10 pour AES-128).
    :return: Clé maître K0 sous forme de bytes.
    """
    assert len(round_key) == 16, 
    
    current_key = round_key
    for i in range(rounds - 1, -1, -1):  # De round 9 à 0
        # Diviser la clé en 4 mots de 4 octets
        a2 = current_key[0:4]   # w[4(r+1)]
        b2 = current_key[4:8]   # w[4(r+1)+1]
        c2 = current_key[8:12]  # w[4(r+1)+2]
        d2 = current_key[12:16] # w[4(r+1)+3]

        # Inverser les opérations du Key Schedule
        d1 = xor_bytes(d2, c2)  # w[4r+3] = w[4(r+1)+3] ^ w[4(r+1)+2]
        c1 = xor_bytes(c2, b2)  # w[4r+2] = w[4(r+1)+2] ^ w[4(r+1)+1]
        b1 = xor_bytes(b2, a2)  # w[4r+1] = w[4(r+1)+1] ^ w[4(r+1)]
        
        # Inverser w[4r] = w[4(r+1)] ^ SubWord(RotWord(w[4r+3])) ^ Rcon[r]
        temp = rot_word(d1)         # RotWord(w[4r+3])
        temp = sub_word(temp)       # SubWord(RotWord(w[4r+3]))
        temp = xor_bytes(temp, rcon[i])  # SubWord(RotWord(w[4r+3])) ^ Rcon[r]
        a1 = xor_bytes(a2, temp)    # w[4r] = w[4(r+1)] ^ temp

        # Recomposer la clé pour le tour précédent
        current_key = a1 + b1 + c1 + d1
    
    return current_key

def update_progress_bar(stdscr, progress, max_x, progress_y):
    """Met à jour la barre de progression en bas de l'écran."""
    bar_width = min(max_x - 20, 50)  # Limite la largeur pour éviter les débordements
    filled = int(bar_width * progress)
    bar = "#" * filled + "-" * (bar_width - filled)
    progress_msg = f"Progression: [{bar}] {int(progress * 100)}%"
    try:
        # Tronquer le message si nécessaire pour éviter les erreurs
        stdscr.addstr(progress_y, 0, progress_msg[:max_x - 1])
    except curses.error:
        pass  # Ignorer l'erreur si l'écriture échoue
    stdscr.refresh()

def recover_key(stdscr, traces, cto, pti):
    """Récupère la clé AES avec curses pour gérer l'affichage."""
    recovered_key = []
    stdscr.clear()
    curses.curs_set(0)  # Masquer le curseur

    # Position fixe pour la barre de progression (en bas)
    max_y, max_x = stdscr.getmaxyx()
    if max_y < 17:  # Vérifier si l'écran est assez grand
        stdscr.addstr(0, 0, "Erreur : Terminal trop petit (minimum 17 lignes)")
        stdscr.refresh()
        stdscr.getch()
        return []

    progress_y = max_y - 1  # Dernière ligne pour la barre
    log_y = 0  # Ligne courante pour les logs

    total_iterations = 16 * 256  # 16 octets × 256 hypothèses
    current_iteration = 0

    for target_key_byte_index in range(16):
        max_correlations = np.zeros(256)
        
        # Calcul des corrélations pour chaque hypothèse de clé
        for key_guess in range(256):
            hamming_distances = []
            for i in range(len(cto)):
                hw = hamming_distance(sbox_inverse[cto[i][target_key_byte_index] ^ key_guess], 
                                      cto[i][shift_rows_id(target_key_byte_index)])
                hamming_distances.append(hw)
            
            hamming_distances = np.array(hamming_distances)
            correlations = []
            
            for trace_index in range(traces.shape[1]):
                corr, _ = pearsonr(hamming_distances, traces[:, trace_index])
                correlations.append(corr)
            
            max_correlations[key_guess] = max(abs(np.array(correlations)))
            
            # Mise à jour fluide de la barre pour chaque hypothèse
            current_iteration += 1
            progress = current_iteration / total_iterations
            update_progress_bar(stdscr, progress, max_x, progress_y)
        
        # Meilleure hypothèse
        best_key_byte = np.argmax(max_correlations)
        recovered_key.append(best_key_byte)

        # Affichage de l'octet récupéré au-dessus
        log_msg = f"Octet {target_key_byte_index} de la clé récupéré : {hex(best_key_byte)}"
        try:
            stdscr.addstr(log_y, 0, log_msg)
        except curses.error:
            break 
        log_y += 1
        stdscr.refresh()

    #stdscr.getch()  # Attendre une touche pour quitter
    return recovered_key

def main():
    start_time = time.time()
    
    # Chargement des données
    try:
        data_traces = scipy.io.loadmat('Traces.mat')
        data_cto = scipy.io.loadmat('CTO.mat')
        data_pti = scipy.io.loadmat('PTI.mat')
    except FileNotFoundError as e:
        print(f"Erreur : Impossible de charger un fichier .mat - {e}")
        return

    trace = data_traces['Traces']
    traces = trace[:, 7000:7001]  # Fenêtre temporelle
    cto = data_cto['CTO']
    pti = data_pti['PTI']

    # Récupération de la clé K10 avec curses
    print("Récupération de la clé K10 (appuyez sur une touche pour continuer après l'affichage)...")
    key_recovered = curses.wrapper(recover_key, traces, cto, pti)
    if not key_recovered:
        print("Échec de la récupération de la clé K10")
        return
    round_key = ' '.join([f'{x:02x}' for x in key_recovered])
    print("\nClé K10 récupérée :")
    print(round_key)

    # Calcul de la clé K0
    print("\nCalcul de la clé K0...")
    master_key = inverse_key_schedule(key_recovered)
    print("Clé K0 :")
    print(' '.join([f'{x:02x}' for x in master_key]))

    # Temps d'exécution
    elapsed_time = time.time() - start_time
    print(f"\nTemps total d'exécution : {elapsed_time:.2f} secondes")

    # Nombre minimal de traces (exemple avec NB traces)
    start_time = time.time()
    nb_trace = 610
    print(f"\nTest avec {nb_trace} traces pour estimer le minimum...")
    traces_reduced = trace[:nb_trace, 7000:7001]
    key_reduced = curses.wrapper(recover_key, traces_reduced, cto[:nb_trace], pti[:nb_trace])
    if key_reduced:
        print(f"Clé avec {nb_trace} traces :")
        print(' '.join([f'{x:02x}' for x in key_reduced]))
    elapsed_time = time.time() - start_time
    print(f"\nTemps total d'exécution : {elapsed_time:.2f} secondes")


if __name__ == "__main__":
    main()
```

### Vérification de la clé

```python
import numpy as np
import scipy.io
from Crypto.Cipher import AES

def verify_key(key_hex):
    # Charger les textes clairs et chiffrés
    pti = scipy.io.loadmat('PTI.mat')['PTI']
    cto = scipy.io.loadmat('CTO.mat')['CTO']
    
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
```