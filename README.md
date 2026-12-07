# Challenge Side-Channels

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
