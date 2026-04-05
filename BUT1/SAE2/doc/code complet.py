import tkinter as tk
from tkinter import simpledialog
from random import randint
import serial.tools.list_ports as prtlst
import serial
from tkinter import messagebox


# Déclaration du chemin du port à ouvrir
portSerie = None
portSerie_USB = None
arret = False
Resultat = None
trame=None


# Fonction pour rechercher le port STM32
def recherche_port_STM32():
    listeDesPorts = prtlst.comports()
    Recherche = ['STM32', 'STLink', 'USB']
    available_ports = [pt[0] for pt in listeDesPorts]
    print("Ports disponibles :", available_ports)


    for i in range(len(Recherche)):
        for pt in listeDesPorts:
            if Recherche[i] in pt[1]:  # Recherche 'STM32' 'STLink' ou 'USB' dans la description du port
                return pt[0]
    return None

def verification_usb():
    global port
    if portSerie and portSerie.isOpen():
        dessin.itemconfig(led, fill='green')
    else:
        dessin.itemconfig(led, fill='red')
        
# Fonction pour établir la connexion avec la carte STM32
def connexion_carte():
    global portSerie, portSerie_USB


    # Fermer la connexion série existante s'il y en a une
    if portSerie and portSerie.isOpen():
        portSerie.close()


    # Recherche du port STM32
    portSTM32 = recherche_port_STM32()


    # Vérifier si le port a été trouvé
    if portSTM32:
        try:
            # Ouvrir la connexion série avec le port STM32
            portSerie = serial.Serial(port=portSTM32, baudrate=921600, bytesize=serial.EIGHTBITS)
            print("Connexion avec la carte STM32 établie sur le port", portSTM32)


            # Fermer la connexion série USB existante s'il y en a une
            if portSerie_USB and portSerie_USB.isOpen():
                portSerie_USB.close()
                
            verification_usb()
        except (serial.SerialException) as e:
            print("Erreur lors de la connexion à la carte STM32 :", str(e))



# Fonction pour lire les données du port série STM32
def lire_donnees_stm32():
    global portSerie, trame

    if portSerie and portSerie.isOpen():
        try:
            donnee = portSerie.read(size=1200)
            trame = donnee.hex()
            print("Lecture des données depuis STM32 :", trame)
            return trame
        except serial.SerialException as e:
            print("Erreur lors de la lecture des données depuis STM32 :", str(e))
    return None




# Générateur de données
def generateur_niveau(intNiveau): 
    byteDonneeEnvoyee = b''
    for i in range(100):
        intAlea = randint(0, intNiveau)
        if intAlea == 3:
            intAlea = 7
        elif intAlea == 2:
            intAlea = 3
        byteDonneeEnvoyee += (10 * 16**7 + 11 * 16**6 + 16**5 + 7 * 16**4 + 12 * 16**3 + 13 * 16**2 + intAlea).to_bytes(4, byteorder='big')
    return byteDonneeEnvoyee


def generateur_donnees():
    intNiveau = randint(0, 3)
    return generateur_niveau(intNiveau)


def nombre_suivant_chaque_CD0(trame): # Fonction pour trouver le numéro suivant après chaque 'cd0'
    resultat = [] 
    index = 0
    while index < len(trame):  
        if trame[index:index + 3] == 'cd0':
            index += 3
            if index < len(trame) and trame[index:index + 2] != 'cd':
                resultat.append(trame[index])
        index += 1
    return max(resultat)


# Initial generation of random data
trame = generateur_donnees()

# fonction pour definirle générateur data 
def generer_alea():
    global arret, trame, Resultat
    if not arret:
        trame = generateur_donnees() # génerateur 
        resultat_data = trame.hex() #convertir le générateur data 
        print("Données générées :", resultat_data) # printer le générateur data 
        Resultat = nombre_suivant_chaque_CD0(resultat_data) # calculer le resultat de base avec le génerateur data 
        print("MAX :", Resultat) # printer le resultat 
        mettre_a_jour_couleur_rectangle() # mettre à jour les couleurs rectangles
        verification_usb() # verifie l'usb 
        mode_label.config(text="Mode : test ") # en fonction du mode (test) 
    else:
        mettre_a_jour_aleatoire(0)
        mode_label.config(text="Mode : off")# en fonction du mode (off)  

    fenetre_sono.after(90, generer_alea) #Appelez à nouveau la fonction après 90 millisecondes

def toggle_mode(): # fonction pour changer de mode 
    global arret, Resultat 
    if arret:
        arret = False
    else: # arret l'ouverture des ports 
        if portSerie and portSerie.isOpen():
            portSerie.close()
        arret = True 
        # Test du label
        mode_label.config(text="Mode: Sonomètre") 

    fenetre_sono.after(400, generer_alea) # Planifier la génération de valeurs aléatoires

def mettre_a_jour_aleatoire(nombre_de_led): # mettre a jour les couleurs des rectangles 
    if nombre_de_led >= 1: # met a jour le rectangle vert 
        dessin.itemconfig(rectangle1, fill="lime")
    else:
        dessin.itemconfig(rectangle1, fill="darkgreen")


    if nombre_de_led >= 2: # met a jour le rectangle jaune 
        dessin.itemconfig(rectangle2, fill="yellow")
    else:
        dessin.itemconfig(rectangle2, fill="goldenrod")


    if nombre_de_led >= 3: # met a jour le rectangle rouge 
        dessin.itemconfig(rectangle3, fill="red")
    else:
        dessin.itemconfig(rectangle3, fill="#8B2323")


def mettre_a_jour_couleur_rectangle():
    global Resultat, trame
    # Si le port série STM32 est ouvert, lire les données du STM32
    if portSerie and portSerie.isOpen():
        trame = lire_donnees_stm32()
        if trame:
            Resultat = nombre_suivant_chaque_CD0(trame)

    print("Resultat :", Resultat)
    # Logique de traitement des données inchangée
    result_int = int(Resultat, 16)
    bit_1 = result_int & 0b001
    bit_2 = result_int & 0b010
    bit_3 = result_int & 0b100


    if bit_1:
        dessin.itemconfig(rectangle1, fill="lime")
    else:
        dessin.itemconfig(rectangle1, fill="darkgreen")
        
    if bit_2:
        dessin.itemconfig(rectangle2, fill="yellow")
    else:
        dessin.itemconfig(rectangle2, fill="goldenrod")

    if bit_3:
        dessin.itemconfig(rectangle3, fill="red")
    else:
        dessin.itemconfig(rectangle3, fill="#8B2323")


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


button2 = tk.Button(dessin, text="connexion carte", bg='blue', fg='white', command=connexion_carte)
boutton3 = tk.Button(dessin, text="test", bg="blue", fg='white', command=toggle_mode)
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