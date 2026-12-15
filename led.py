import time
import threading
import tkinter as tk
from flux_led import WifiLedBulb
from PIL import ImageGrab
from screeninfo import get_monitors

# Variables globales
is_running = False
color_thread = None

# Sensibilité initiale et luminosité par défaut
sensitivity = 0.5  # Délai entre chaque mise à jour (en secondes)
brightness = 100   # Luminosité initiale (en pourcentage)
current_color = (0, 0, 0)  # Couleur actuelle des LED

def get_dominant_color():
    """Capture l'écran et calcule la couleur dominante."""
    screen = get_monitors()[0]  # Prend le premier moniteur
    screenshot = ImageGrab.grab(bbox=(screen.x, screen.y, screen.width, screen.height))
    screenshot = screenshot.resize((100, 100))  # Réduire la taille pour accélérer le traitement
    pixels = list(screenshot.getdata())
    r, g, b = map(lambda x: int(sum(x) / len(pixels)), zip(*pixels))
    return r, g, b

def interpolate_color(current, target, steps):
    """Interpole progressivement la couleur actuelle vers la couleur cible."""
    r1, g1, b1 = current
    r2, g2, b2 = target

    for step in range(1, steps + 1):
        r = r1 + (r2 - r1) * step // steps
        g = g1 + (g2 - g1) * step // steps
        b = b1 + (b2 - b1) * step // steps
        yield (r, g, b)

def set_led_color(bulb, color):
    """Définir la couleur et la luminosité des LED."""
    try:
        r, g, b = color
        # Applique la luminosité à la couleur
        r = int(r * (brightness / 100))
        g = int(g * (brightness / 100))
        b = int(b * (brightness / 100))
        bulb.setRgb(r, g, b)
    except Exception as e:
        print(f"Erreur lors de la mise à jour de la couleur des LED : {e}")

def color_sync():
    """Boucle pour synchroniser les couleurs des LED avec l'écran."""
    global is_running, sensitivity, current_color
    # Adresse IP des LED (remplacez par la vôtre)
    LED_IP = "192.168.1.63"  # Remplacez par l'adresse IP de vos LED
    bulb = WifiLedBulb(LED_IP)

    try:
        bulb.refreshState()
        print(f"Connecté aux LED : {bulb.getRgb()} (État initial)")
    except Exception as e:
        print(f"Impossible de se connecter aux LED : {e}")
        return

    while is_running:
        target_color = get_dominant_color()
        print(f"Couleur cible : {target_color}")
        
        # Transition douce entre les couleurs
        for color in interpolate_color(current_color, target_color, steps=10):
            set_led_color(bulb, color)
            time.sleep(sensitivity / 10)  # Diviser le délai total pour chaque étape
        current_color = target_color  # Met à jour la couleur actuelle

    # Éteindre les LED lorsque la synchronisation est arrêtée
    bulb.turnOff()
    print("LED éteintes.")

def start_sync():
    """Démarre le thread pour synchroniser les couleurs."""
    global is_running, color_thread
    if not is_running:
        is_running = True
        color_thread = threading.Thread(target=color_sync)
        color_thread.start()
        print("Synchronisation des couleurs démarrée.")
        play_button.config(state=tk.DISABLED)
        stop_button.config(state=tk.NORMAL)

def stop_sync():
    """Arrête la synchronisation des couleurs."""
    global is_running
    if is_running:
        is_running = False
        if color_thread is not None:
            color_thread.join()  # Attendez que le thread se termine proprement
        print("Synchronisation des couleurs arrêtée.")
        play_button.config(state=tk.NORMAL)
        stop_button.config(state=tk.DISABLED)

def update_sensitivity(val):
    """Met à jour la sensibilité (délai entre les changements de couleur)."""
    global sensitivity
    sensitivity = float(val)  # Convertit la valeur du curseur en flottant
    print(f"Sensibilité mise à jour : {sensitivity} secondes")

def update_brightness(val):
    """Met à jour la luminosité (intensité des LED)."""
    global brightness
    brightness = int(val)  # Convertit la valeur du curseur en entier
    print(f"Luminosité mise à jour : {brightness}%")

# Créez la fenêtre tkinter
root = tk.Tk()
root.title("Contrôle LED Synchronisation")

# Créez les boutons
play_button = tk.Button(root, text="Play", command=start_sync, width=15)
play_button.pack(pady=10)

stop_button = tk.Button(root, text="Stop", command=stop_sync, width=15, state=tk.DISABLED)
stop_button.pack(pady=10)

# Créez le curseur pour ajuster la sensibilité
sensitivity_slider = tk.Scale(root, from_=0.1, to=2.0, resolution=0.1, orient="horizontal", label="Sensibilité (seconds)")
sensitivity_slider.set(0.5)  # Valeur initiale du curseur
sensitivity_slider.pack(pady=20)
sensitivity_slider.bind("<Motion>", lambda event: update_sensitivity(sensitivity_slider.get()))

# Créez le curseur pour ajuster la luminosité
brightness_slider = tk.Scale(root, from_=0, to=100, resolution=1, orient="horizontal", label="Luminosité (%)")
brightness_slider.set(100)  # Luminosité par défaut
brightness_slider.pack(pady=20)
brightness_slider.bind("<Motion>", lambda event: update_brightness(brightness_slider.get()))

# Démarrer l'interface graphique
root.mainloop()
