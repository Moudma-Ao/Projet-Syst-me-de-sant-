# -*- coding: utf-8 -*-
"""
Created on Sun Mar  1 10:10:43 2026

@author: Pc
"""
import tkinter as tk
from tkinter import messagebox
from database import ajouter_medecin_avec_acces, recuperer_medecins, modifier_medecin, supprimer_medecin_db

class FenetreAdmin:
    def __init__(self, parent, username):
        self.win = tk.Toplevel(parent)
        self.win.title(f"Panneau Administration - {username}")
        self.win.geometry("600x700")
        self.win.config(bg="#34495e")

        tk.Label(self.win, text="GESTION DES MÉDECINS ET ACCÈS", font=("Arial", 16, "bold"), 
                 fg="white", bg="#34495e").pack(pady=20)

        #ZONE DE SAISIE (FORMULAIRE)
        frame_form = tk.LabelFrame(self.win, text="Informations du Médecin", 
                                   padx=10, pady=10, bg="#ecf0f1")
        frame_form.pack(padx=20, fill="x")

        # Nom
        tk.Label(frame_form, text="Nom (Identifiant):", bg="#ecf0f1").grid(row=0, column=0, sticky="w")
        self.ent_nom = tk.Entry(frame_form, width=30)
        self.ent_nom.grid(row=0, column=1, pady=5)

        # Prénom
        tk.Label(frame_form, text="Prénom:", bg="#ecf0f1").grid(row=1, column=0, sticky="w")
        self.ent_prenom = tk.Entry(frame_form, width=30)
        self.ent_prenom.grid(row=1, column=1, pady=5)

        # Spécialité
        tk.Label(frame_form, text="Spécialité:", bg="#ecf0f1").grid(row=2, column=0, sticky="w")
        self.ent_spec = tk.Entry(frame_form, width=30)
        self.ent_spec.grid(row=2, column=1, pady=5)

        # Mot de passe (Nouveau : nécessaire pour la connexion du médecin)
        tk.Label(frame_form, text="Mot de passe:", bg="#ecf0f1").grid(row=3, column=0, sticky="w")
        self.ent_pwd = tk.Entry(frame_form, width=30, show="*")
        self.ent_pwd.insert(0, "1234") # Valeur par défaut
        self.ent_pwd.grid(row=3, column=1, pady=5)

        #BOUTONS D'ACTION (LES 3 BOUTONS)
        frame_btns = tk.Frame(self.win, bg="#34495e")
        frame_btns.pack(pady=15)

        tk.Button(frame_btns, text="AJOUTER", bg="#27ae60", fg="white", width=12,
                  command=self.action_ajouter).pack(side="left", padx=5)
        
        tk.Button(frame_btns, text="MODIFIER", bg="#f39c12", fg="white", width=12,
                  command=self.action_modifier).pack(side="left", padx=5)
        
        tk.Button(frame_btns, text="SUPPRIMER", bg="#c0392b", fg="white", width=12,
                  command=self.action_supprimer).pack(side="left", padx=5)

        #LISTE DES MÉDECINS
        tk.Label(self.win, text="Liste des médecins enregistrés (Cliquez pour éditer) :", 
                 fg="white", bg="#34495e").pack()
        
        self.listbox = tk.Listbox(self.win, width=70, height=10, font=("Courier", 10))
        self.listbox.pack(padx=20, pady=10)
        
        self.listbox.bind('<<ListboxSelect>>', self.remplir_formulaire)

        self.charger_donnees()

    def charger_donnees(self):
        self.listbox.delete(0, tk.END)
        self.medecins_data = recuperer_medecins()
        for m in self.medecins_data:
            affichage = f"ID:{m[0]} | Dr {m[1].upper()} {m[2]} ({m[3]})"
            self.listbox.insert(tk.END, affichage)

    def remplir_formulaire(self, event):
        try:
            index = self.listbox.curselection()[0]
            selection = self.medecins_data[index]
            self.ent_nom.delete(0, tk.END)
            self.ent_nom.insert(0, selection[1])
            self.ent_prenom.delete(0, tk.END)
            self.ent_prenom.insert(0, selection[2])
            self.ent_spec.delete(0, tk.END)
            self.ent_spec.insert(0, selection[3])
        except IndexError:
            pass

    def action_ajouter(self):
        n = self.ent_nom.get().strip()
        p = self.ent_prenom.get().strip()
        s = self.ent_spec.get().strip()
        pwd = self.ent_pwd.get().strip()

        if n and p and s and pwd:
            # On utilise la fonction qui crée aussi l'utilisateur
            if ajouter_medecin_avec_acces(n, p, s, pwd):
                self.charger_donnees()
                self.vider_champs()
                messagebox.showinfo("Succès", f"Médecin et compte créés !\nLogin: {n}\nMDP: {pwd}")
            else:
                messagebox.showerror("Erreur", "Cet identifiant (nom) est déjà utilisé.")
        else:
            messagebox.showwarning("Attention", "Veuillez remplir tous les champs")

    def action_modifier(self):
        try:
            index = self.listbox.curselection()[0]
            id_med = self.medecins_data[index][0]
            n, p, s = self.ent_nom.get(), self.ent_prenom.get(), self.ent_spec.get()
            if n and p and s:
                modifier_medecin(id_med, n, p, s)
                self.charger_donnees()
                messagebox.showinfo("Succès", "Informations mises à jour")
            else:
                messagebox.showwarning("Erreur", "Champs vides")
        except IndexError:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un médecin")

    def action_supprimer(self):
        try:
            index = self.listbox.curselection()[0]
            id_med = self.medecins_data[index][0]
            if messagebox.askyesno("Confirmation", "Supprimer ce médecin et son accès ?"):
                supprimer_medecin_db(id_med)
                self.charger_donnees()
                self.vider_champs()
        except IndexError:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un médecin")

    def vider_champs(self):
        self.ent_nom.delete(0, tk.END)
        self.ent_prenom.delete(0, tk.END)
        self.ent_spec.delete(0, tk.END)
        self.ent_pwd.delete(0, tk.END)
        self.ent_pwd.insert(0, "1234")