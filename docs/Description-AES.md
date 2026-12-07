# AES 128-bit

----

# 1. Description algorithme AES

## Préparation : Key Expansion

Génère 11 clés de round (10 rounds + clé initiale) à partir de la clé secrète de 128 bits.

## Round 0 (Premier Round - Prétraitement) :

### AddRoundKey

XOR entre le bloc de données (16 octets) et la clé de round 0 (clé originale).

## Rounds 1 à 9 (Rounds Principaux) :

Chaque round comprend 4 étapes :

### 1. SubBytes

Transformation non-linéaire via la S-box.
Chaque octet du bloc est remplacé par sa valeur dans la table de substitution.

### 2. ShiftRows

Décalage cyclique des lignes de la matrice d'état :

Ligne 0 : 0 octet décalé.
Ligne 1 : 1 octet vers la gauche.
Ligne 2 : 2 octets vers la gauche.
Ligne 3 : 3 octets vers la gauche.

### 3. MixColumns

Transformation linéaire qui mélange les colonnes via une multiplication matricielle dans GF(2⁸).

### 4. AddRoundKey

XOR entre le bloc et la clé de round courante (clés issues de la Key Expansion).

## Round 10 (Dernier Round - Pas de MixColumns) :

1. SubBytes
2. ShiftRows
3. AddRoundKey (Pas de MixColumns) - XOR avec la dernière clé (clé 10).

# 2. Détails algo

- **La première ronde** : on exploite la relation \( \text{SBox}(\text{plaintext}[i] \oplus k_i) \).  
- **La dernière ronde** : on exploite la relation \( \text{SBox}^{-1}(\text{ciphertext}[i] \oplus k_i) \) (en tenant compte de la structure finale d’AES, qui diffère légèrement selon qu’on inclut ou non la transformation MixColumns).


# 3. Hypothèses

## Consomation

1. MixColumns (Le plus énergivore)
Multiplication dans GF(2⁸) : Opérations matricielles coûteuses en calculs (combinaisons linéaires avec multiplications et additions).

Hardware : Requiert des portes logiques complexes (XOR + shifts).

2. SubBytes (Substitution)
Accès à la S-box : En hardware, implique des mémoires précalculées (ROM/RAM) consommatrices.

En software, dépend de l’implémentation (tableaux lookup → cache CPU).

3. Key Expansion (Si calculée à la volée)
Génération des clés de round via rotations, XOR et S-box → similaire à SubBytes.

4. AddRoundKey
Simple XOR bit à bit → léger en énergie (opération matérielle native).

5. ShiftRows (Le moins énergivore)
Simple décalage de bits sans calcul → juste un réarrangement de données.

Ordre Résumé :
MixColumns > SubBytes > Key Expansion > AddRoundKey > ShiftRows


