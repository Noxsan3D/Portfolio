import tkinter as tk
from tkinter import simpledialog
from random import randint
import serial.tools.list_ports as prtlst
import serial
from tkinter import messagebox


def detruire ():
    fenetre_sono.destroy()
    print("fenetre fermer")

# Création de l'interface graphique
fenetre_sono = tk.Tk()
fenetre_sono.title("Sonomètre virtuel")
fenetre_sono.protocol("WM_DELETE_WINDOW",detruire)
dessin = tk.Canvas(fenetre_sono, width=900, height=700, background='grey')


# Création du label pour indiquer le mode
mode_label = tk.Label(dessin, text="Mode: Sonomètre", font=('Helvetica', 12), fg='white', bg='grey')
mode_label_window = dessin.create_window(450, 680, window=mode_label)


# création colored rectangles
rectangle1 = dessin.create_rectangle(250, 360, 350, 510, fill="darkgreen")
rectangle2 = dessin.create_rectangle(350, 250, 500, 510, fill="goldenrod")
rectangle3 = dessin.create_rectangle(450, 150, 560, 510, fill="#8B2323")


# Création des boutons et ajout d'un callback à chaque clic sur


button2 = tk.Button(dessin, text="connexion carte", bg='blue', fg='white')
boutton3 = tk.Button(dessin, text="test", bg="blue", fg='white')
button2.pack()
boutton3.pack()
button2_window = dessin.create_window(700, 630, window=button2)
boutton3_window = dessin.create_window(200, 630, window=boutton3)


# création led couleur vert ou rouge
led = dessin.create_oval(620, 640, 600, 620, outline="black", fill='red', tags="led")


# création text db au centre de la fenêtre
texte_sonometre_virtuel = dessin.create_text(450, 50, text="sonomètre virtuel", font=('Helvetica', 26, 'bold'), fill='ghostwhite')
dessin.pack()

# Exécutez la boucle principale de Tkinter
fenetre_sono.mainloop()