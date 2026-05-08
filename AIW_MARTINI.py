import tkinter as tk 
from tkinter import ttk 
import serial.tools.list_ports
import serial 

ser = None 

"""PORT"""   

# Fonction pour détecter les ports COM disponibles
def detect_com_ports():
    ports = serial.tools.list_ports.comports()
    return [port.device for port in ports]
    

# Fonction pour ouvrir le port sélectionné.
def open_port():
    global ser 
    port = com_port.get()
    try: 
        baud_rate = int(baudrate_entry.get())
        parity_value = parity_var.get() # Obtenir la valeur de la parité sélectionnée
      
        if parity_value == 1:
            parity = serial.PARITY_ODD # Parité impaire
        elif parity_value == 2:
            parity = serial.PARITY_EVEN # Paire paire
        else:
            parity = serial.PARITY_NONE # Pas de parité 

        ser = serial.Serial(port, baudrate=baud_rate, parity=parity, timeout=0.1)
        status_label.config(text="Connecté à " + port, fg="green")

    except serial.SerialException as e :
        status_label.config(text="Impossible de se connecter à " + port, fg="red")

# Fonction pour fermer le port série
def close_port():
    global ser
    if ser and ser.is_open:
        ser.close()
    

"""BAUD RATE"""

def baudrate_selected(event=None):
    try:
        new_baud_rate = int(baudrate_entry.get())
        if ser and ser.is_open:
            ser.baudrate = new_baud_rate
            status_label.config(text=f"Baudrate modifié à {new_baud_rate}", fg="blue")
            update_serial_settings(new_baud_rate)
        else:
            status_label.config(text="Le port série n'est pas ouvert", fg="red")
    except ValueError:
        status_label.config(text="Valeur de baudrate invalide", fg="red")

# Définition des valeurs de baudrate disponibles
def get_baud_rates():
    return [600, 1200, 2400, 4800, 9600, 19200, 38400, 115200]

# Configuration de la combobox avec les baudrates disponibles
def configure_baudrate_combobox():
    baud_rates = get_baud_rates()
    baudrate_entry.config(values=baud_rates)
    baudrate_entry.current(4)  # Sélectionne l'élement par défaut de la liste

# Fonction principale pour gérer la sélection du baudrate et sa mise à jour
def baudrate():
    baudrate_selected()

"""PARITE"""

# Fonction pour modifier la Parité
def set_parity():
    global ser
    parity_value = parity_var.get()
    try:
        if ser and ser.is_open:
            if parity_value == 1:
                ser.parity = serial.PARITY_ODD  # Parité impaire
            elif parity_value == 2:
                ser.parity = serial.PARITY_EVEN  # Parité paire
            else:
                ser.parity = serial.PARITY_NONE  # Pas de parité
            status_label.config(text=f"Parité modifiée : {ser.parity}", fg="blue")
            update_serial_settings(ser.baudrate)                                                        # peut être ser.parity ???
        else:
            status_label.config(text="Le port série n'est pas ouvert", fg="red")
    except serial.SerialException as e:
        status_label.config(text=f"Erreur de modification de parité : {str(e)}", fg="red")

"""BITS DE DONNEES"""

# Fonction pour mettre à jour les bits de données
def update_data_bits():
    global ser
    try:
        if ser and ser.is_open:
            new_data_bits = data_bits_var.get()
            ser.bytesize = new_data_bits
            status_label.config(text=f"Bits de données modifiés : {new_data_bits}", fg="blue")
            update_serial_settings(ser.bytesize)
        else:
            status_label.config(text="Le port série n'est pas ouvert", fg="red")
    except serial.SerialException as e:
        status_label.config(text=f"Erreur de modification des bits de données: {str(e)}", fg="red")

"""MAJ PORT"""

# Fonction pour mettre à jour les paramètres du port série en fonction des paramètres de l'afficheur
def update_serial_settings(new_baud_rate):
    global ser
    try:
        if ser and ser.is_open:
            # Récupérer les paramètres de l'afficheur
            new_data_bits = data_bits_var.get()  # Récupérer le nombre de bits de données 
            display_parity = parity_var.get()  # Récupère la parité 
        
            # Mettre à jour les paramètres du port série
            ser.baudrate = new_baud_rate
            ser.bytesize = new_data_bits
            if display_parity == 1:
                ser.parity = serial.PARITY_ODD # Parité impaire
            elif display_parity == 2:
                ser.parity = serial.PARITY_EVEN # Parité paire
            else:
                ser.parity = serial.PARITY_NONE # Pas de parité

            status_label.config(text=f"Paramètres : {new_data_bits} bits \nde données, Parité {display_parity}" , fg="blue") 
        else:
            status_label.config(text="Le port série n'est pas ouvert", fg="red")
    except serial.SerialException as e:
        status_label.config(text=f"Erreur de mise à jour des paramètres du port série: {str(e)}", fg="red")

# Fonction pour nettoyer l'historique des messages
def clear_message_log():
    message_log.config(state="normal")
    message_log.delete("1.0", tk.END)  # Supprime tout le texte dans le widget Text
    message_log.config(state="disabled")

""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
"""""""""""""""""""""""""""""""""""""""""""""""""""""""""
""""""""""""""Fonctions d'envoi de trames"""""""""""""""""
"""""""""""""""""""""""""""""""""""""""""""""""""""""""""
"""""""""""""""""""""""""""""""""""""""""""""""""""""""""

# Fonction pour enregistrer un message.
def send_message_ID(): 
    address = address_aff_entry.get() #adresse de l'afficheur
    message_text = message_entry.get()

    # Tant que le message fait moins de 40 caractères, ajouter un espace pour remplir 
    while len(message_text) < 40 : 
        message_text += " "

    # Déclaration variable numéro message
    ID_message = ID_message_en.get()

    # Trame enregistrement message
    message = STX + address + GS + ID_message + GS + message_text + ETX

    # Envoyer le message sur le port série
    if ser and ser.is_open:
        ser.write(message.encode())

        # Ajouter le message à l'historique
        message_log.config(state="normal")
        message_log.insert("end", "Envoyé : " + message_text + "\n")
        message_log.config(state="disabled")
    else: 
        #Afficher message erreur si port série fermé
        message_log.config(state="normal")
        message_log.insert("end", "Erreur : le port série n'est \n pas ouvert" + "\n")

# Fonction pour appeler un message.
def send_message():
    address = address_aff_entry.get() #adresse de l'afficheur 
    ID_message = ID_mess.get()

    # Trame appel message
    message = SOH + address + GS + ID_message + EOT

    # Envoyer message sur le port série
    if ser and ser.is_open: 
        ser.write(message.encode())

        #Ajouter le message à l'historique 
        message_log.config(state="normal")
        message_log.insert("end", "Appelé : " + ID_message + "\n")
        message_log.config(state="disabled")
    else : 
        #Afficher message erreur si port série fermé
        message_log.config(state="normal")
        message_log.insert("end", "Erreur : le port série n'est \n pas ouvert" + "\n")

# Caractères de la trame
STX = chr(2)  #$02
GS = chr(29)  #$1D
ETX = chr(3)  #$03
SOH = chr(1)  #$01
EOT = chr(4)  #$04


""""""""""""""""""""""""""""""""""""""""""""""""""""""""
""""""""""""""""""""""""""""""""""""""""""""""""""""""""
"""""""""""""""" Visuel du Logiciel"""""""""""""""""""""
""""""""""""""""""""""""""""""""""""""""""""""""""""""""
""""""""""""""""""""""""""""""""""""""""""""""""""""""""

#Fenêtre principale
root = tk.Tk()
root.title("Logiciel Afficheur Industriel")
root.config(bg = "#CFCFCF")
root.geometry("470x600")
root.resizable(False,False)

# Left Frame
left_frame = tk.Frame(root, bg="#CFCFCF")
left_frame.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)

# Right Frame
right_frame = tk.Frame(root, bg="#CFCFCF")
right_frame.pack(side=tk.RIGHT, padx=10, fill=tk.BOTH, expand=True)

"""
Port de communication 
"""

tk.Label(left_frame, text="PARAMETRES DE PORT", font=("Helvetica", 10, "bold"), relief="solid", bg="#CFCFCF", border=3, padx=5, height=2).pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()

#Ajout d'un label pour la liste déroulante des ports COM
com_port_label = tk.Label(left_frame, text="Port COM", bg="#CFCFCF")
com_port_label.pack()

# Appel de la fonction pour obtenir les ports COM disponibles
Com_Port_dispo = detect_com_ports()

#Ajout d'une liste déroulante pour les ports COM
com_port = ttk.Combobox(left_frame, values=Com_Port_dispo, width=10) 
com_port.pack()

#Ajout d'un bouton pour ouvrir le port
open_port_button = tk.Button(left_frame, text="Ouvrir le port", relief= "raised", command=open_port, bg="lightgrey")
open_port_button.pack()

#Ajout d'un label pour afficher le statut de connexion 
status_label = tk.Label(left_frame, text="Non Connecté", fg="red")
status_label.pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()

"""Baudrate"""

# Ajout d'un label pour modifier la Baudrate
baudrate_label = tk.Label(left_frame, text="Baudrate", bg="#CFCFCF")
baudrate_label.pack()

# Ajout d'une liste déroulante pour modifier le Baudrate
baudrate_entry = ttk.Combobox(left_frame, width=10)
baudrate_entry.pack() 

# Attache la fonction pour mettre à jour les baud rates lorsque le port COM est sélectionné
com_port.bind("<<ComboboxSelected>>", baudrate_selected)

# Appeler la fonction pour configurer la Combobox dès le début
configure_baudrate_combobox()

# Ajout du bouton pour modifier le Baudrate
baudrate_button = tk.Button(left_frame, text = "Modifier le Baudrate", relief= "raised", command=baudrate, bg="lightgrey")
baudrate_button.pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()

"""Parité"""

# Ajout d'un label pour modifier la parité
parity_var = tk.IntVar()
tk.Label(left_frame, text="Parité", bg="#CFCFCF").pack()
parity_entry_1 = tk.Radiobutton(left_frame, text="Impaire", value=1, variable=parity_var)
parity_entry_1.pack()
parity_entry_2 = tk.Radiobutton(left_frame, text="Paire", value=2, variable=parity_var)
parity_entry_2.pack()
parity_entry_3 = tk.Radiobutton(left_frame, text="Sans", value=0, variable=parity_var)
parity_entry_3.pack()

# Ajout du bouton pour modifier la parité
parity_button = tk.Button(left_frame, text="Modifier la parité", relief= "raised", command=set_parity, bg="lightgrey")
parity_button.pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()

"""BIT DE DONNEES"""

# Ajout d'un label pour modifier les bits de données 
data_bits_label = tk.Label(left_frame, text="Bits de Données", bg="#CFCFCF")
data_bits_label.pack()

data_bits_var = tk.IntVar(value=8)  # Par défaut, 8 bits de données
data_bits_7 = tk.Radiobutton(left_frame, text="7 bits", value=7, variable=data_bits_var)
data_bits_7.pack()
data_bits_8 = tk.Radiobutton(left_frame, text="8 bits", value=8, variable=data_bits_var)
data_bits_8.pack()

# Bouton pour modifier les bits de données
data_bits_button = tk.Button(left_frame, text="Modifier les bits de données", relief="raised", command=update_data_bits, bg="lightgrey")
data_bits_button.pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()
tk.Label(left_frame, text="", background="#CFCFCF").pack()

#Crédits
tk.Label(left_frame, text="COPYRIGHT ® 2024 - EME", bg="#CFCFCF").pack()

"Right Frame"

tk.Label(right_frame, text="PARAMETRES AFFICHEUR", font=("Helvetica", 10, "bold"), relief="solid", bg="#CFCFCF", border=3, padx=5, height=2).pack()
tk.Label(right_frame, text="", background="#CFCFCF").pack()

"""
Enregistrer message
"""

#Ajout d'une zone de texte pour entrer l'adresse de l'afficheur
address_aff = tk.Label(right_frame, text="Adresse Afficheur", bg="#CFCFCF")
address_aff.pack()

# Zone de saisie pour l'adresse de l'afficheur
address_aff_entry = tk.Entry(right_frame, width=5)
address_aff_entry.pack()

# Zone de saisie pour l'ID du message
tk.Label(right_frame, text="ID Message à Enregistrer", bg="#CFCFCF").pack()
ID_message_en = tk.Entry(right_frame, width=5)
ID_message_en.pack()

# Zone de saisie pour le message
tk.Label(right_frame, text="Message à Enregistrer", bg="#CFCFCF").pack()
message_entry = tk.Entry(right_frame, width=30)
message_entry.pack()

#Ajout d'un bouton pour envoyer le message 
send_message_button = tk.Button(right_frame, text="Enregistrer message", relief= "raised", command=send_message_ID, bg="lightgrey")
send_message_button.pack()
tk.Label(right_frame, text="", background="#CFCFCF").pack()

"""
Appeler message
"""

#Ajout d'une zone de texte pour entrer le message 
tk.Label(right_frame, text="ID Message à appeler", bg="#CFCFCF").pack()
ID_mess = tk.Entry(right_frame, width=5)
ID_mess.pack()

#Ajout d'un bouton pour envoyer le message
send_message_ID_button = tk.Button(right_frame, text="Appeler message", relief= "raised", command=send_message, bg="lightgrey")
send_message_ID_button.pack()
tk.Label(right_frame, text="", background="#CFCFCF").pack()

"""
Historique messages
"""

#Ajout d'une zone de texte pour afficher l'historique des messages
message_log = tk.Text(right_frame, height=13, width=30)
message_log.pack()
message_log.config(state="disabled")

# Ajout d'un bouton pour nettoyer l'historique des messages
clear_message_button = tk.Button(right_frame, text="Nettoyer l'historique des messages", command=clear_message_log, bg="lightgrey")
clear_message_button.pack()
tk.Label(right_frame, text="", background="#CFCFCF").pack()

#Boucle principale de tkinter pour lancer la fenêtre 
root.mainloop()