# -*- coding: utf-8 -*-
"""
Created on Sun Mar  1 10:13:44 2026

@author: Pc
"""
import tkinter as tk
from tkinter import messagebox
from database import ajouter_dispo, modifier_dispo, supprimer_dispo, recuperer_toutes_dispos_medecin, recuperer_rdv_medecin

class FenetreMedecin:
    def __init__(self, parent, username):
        self.win = tk.Toplevel(parent)
        self.username = username
        self.win.title(f"Espace Docteur - {username}")
        self.win.geometry("700x750")
        self.win.config(bg="#2c3e50")

        tk.Label(self.win, text=f"GESTION DU PLANNING - DR {username.upper()}", 
                 font=("Arial", 16, "bold"), fg="white", bg="#2c3e50").pack(pady=20)

        #FORMULAIRE DE CRÉNEAUX
        frame_form = tk.LabelFrame(self.win, text="Gestion des Créneaux", padx=10, pady=10, bg="#ecf0f1")
        frame_form.pack(padx=20, fill="x")

        tk.Label(frame_form, text="Date (JJ/MM/AAAA):", bg="#ecf0f1").grid(row=0, column=0, sticky="w")
        self.ent_date = tk.Entry(frame_form, width=20)
        self.ent_date.grid(row=0, column=1, pady=5)

        tk.Label(frame_form, text="Heure (HH:MM):", bg="#ecf0f1").grid(row=1, column=0, sticky="w")
        self.ent_heure = tk.Entry(frame_form, width=20)
        self.ent_heure.grid(row=1, column=1, pady=5)

        #BOUTONS
        frame_btns = tk.Frame(self.win, bg="#2c3e50")
        frame_btns.pack(pady=15)

        tk.Button(frame_btns, text="AJOUTER", bg="#27ae60", fg="white", width=12, command=self.action_ajouter).pack(side="left", padx=5)
        tk.Button(frame_btns, text="MODIFIER", bg="#f39c12", fg="white", width=12, command=self.action_modifier).pack(side="left", padx=5)
        tk.Button(frame_btns, text="SUPPRIMER", bg="#c0392b", fg="white", width=12, command=self.action_supprimer).pack(side="left", padx=5)

        #LISTE DES CRÉNEAUX ET RDV
        tk.Label(self.win, text="Vos Créneaux et Rendez-vous :", fg="white", bg="#2c3e50").pack()
        self.listbox = tk.Listbox(self.win, width=85, height=15, font=("Courier", 10))
        self.listbox.pack(padx=20, pady=10)
        self.listbox.bind('<<ListboxSelect>>', self.remplir_formulaire)

        self.charger_donnees()

    def charger_donnees(self):
        """Affiche les créneaux et indique si un patient a réservé"""
        self.listbox.delete(0, tk.END)
        # 1. On récupère les créneaux
        self.dispos_data = recuperer_toutes_dispos_medecin(self.username)
        
        # 2. On récupère les détails des RDV pris pour faire le lien
        rdvs = recuperer_rdv_medecin(self.username)
        # On crée un dictionnaire pour trouver vite quel patient est sur quel créneau
        dict_rdv = {(r[1], r[2]): (r[0], r[3]) for r in rdvs} # {(date, heure): (patient, urgence)}

        for d in self.dispos_data:
            id_d, date, heure, statut = d
            info_patient = ""
            
            if statut == "Occupé":
                rdv_info = dict_rdv.get((date, heure))
                if rdv_info:
                    patient, urgence = rdv_info
                    urg_txt = " [URGENT]" if urgence == "URGENT" else ""
                    info_patient = f" -> RDV avec : {patient}{urg_txt}"
            
            affichage = f"ID:{id_d:<3} | {date} à {heure} | [{statut}]{info_patient}"
            self.listbox.insert(tk.END, affichage)
            
            # Coloration
            if "URGENT" in info_patient:
                self.listbox.itemconfig(tk.END, fg="red")
            elif statut == "Occupé":
                self.listbox.itemconfig(tk.END, fg="blue")

    def remplir_formulaire(self, event):
        try:
            index = self.listbox.curselection()[0]
            sel = self.dispos_data[index]
            self.ent_date.delete(0, tk.END)
            self.ent_date.insert(0, sel[1])
            self.ent_heure.delete(0, tk.END)
            self.ent_heure.insert(0, sel[2])
        except IndexError: pass

    def action_ajouter(self):
        d = self.ent_date.get()
        h = self.ent_heure.get()
        if d and h:
            # On utilise le retour (True/False) de la fonction ajouter_dispo
            if ajouter_dispo(self.username, d, h):
                self.charger_donnees()
                messagebox.showinfo("Succès", "Créneau ajouté avec succès.")
            else:
                messagebox.showerror("Erreur", "Ce créneau existe déjà dans votre emploi du temps !")
        else:
            messagebox.showwarning("Erreur", "Veuillez remplir la date et l'heure.")

    def action_modifier(self):
        try:
            index = self.listbox.curselection()[0]
            id_dispo = self.dispos_data[index][0]
            modifier_dispo(id_dispo, self.ent_date.get(), self.ent_heure.get())
            self.charger_donnees()
            messagebox.showinfo("Succès", "Créneau modifié")
        except IndexError:
            messagebox.showwarning("Sélection", "Sélectionnez un créneau")

    def action_supprimer(self):
        try:
            index = self.listbox.curselection()[0]
            id_dispo = self.dispos_data[index][0]
            if messagebox.askyesno("Confirmation", "Supprimer ce créneau ?"):
                supprimer_dispo(id_dispo)
                self.charger_donnees()
        except IndexError:
            messagebox.showwarning("Sélection", "Sélectionnez un créneau")