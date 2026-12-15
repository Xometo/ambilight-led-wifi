# Synchronisation d'une ampoule LED Wi-Fi avec l'écran

Petit utilitaire de bureau qui reproduit l'effet « Ambilight » : il capture l'écran en continu, calcule sa couleur moyenne et l'envoie à une ampoule ou un ruban LED Wi-Fi compatible Magic Home. Les changements de couleur sont progressifs pour éviter les à-coups.

## Fonctionnalités

- Capture de l'écran principal et calcul de la couleur dominante
- Transition douce entre deux couleurs
- Interface Tkinter : boutons Play / Stop, réglage de la sensibilité (délai entre deux mises à jour) et de la luminosité
- Synchronisation dans un thread séparé pour garder l'interface réactive

## Installation

```bash
pip install flux_led Pillow screeninfo
python led.py
```

Avant le premier lancement, il faut remplacer l'adresse IP de l'ampoule dans `led.py` (variable `LED_IP`) par celle de la vôtre sur le réseau local.

Le fichier `led.spec` permet de générer un exécutable Windows avec PyInstaller :

```bash
pyinstaller led.spec
```
