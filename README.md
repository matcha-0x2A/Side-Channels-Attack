# Challenge Side-Channels

This project implements a Correlation Side-Channel Analysis (CPA) attack
to recover the secret 128-bit key of a hardware AES-128 implementation
(FPGA) from electromagnetic radiation traces (Traces.mat, 2,000 traces of
10,000 samples) and plaintext/ciphertext pairs (PTI.mat, CTO.mat).  

Using a Hamming distance leakage model targeting the inverse S-Box output
of the final round (Round 10), the scripts compute Pearson correlation
coefficients across all 256 key-byte hypotheses to recover the last  round
key (K10), invert the AES key schedule to retrieve the master key (K0),
and verify it against the ciphertexts. Includes trace visualization, CPU
and optional PyTorch GPU-accelerated key recovery, and key verification tools.


## 1. Documentations

* `Challenge_SCA.pdf` : sujet;
* `Description-AES.md` : une rapide description du fonctionnement AES 128;
* `Rapport.md` : le **support de rendu**;
* Dans `./data`, les données;
* Dans `./src`, les sources python.

## 2. Installation

```bash
python3 -m venv tp-venv
source ./tp-venv/bin/activate
pip install -r requirements.txt
```

## 3. Execution

### Afficher graphe
```bash
python3 src/00-trace_view.py
```

### Calculer octet 0x00
```bash
python3 src/01-round10.py
```

### Recherche K10 & K0
```bash
python3 src/02-global.py
```

### Verification
```bash
python3 src/03-check_key.py
```
