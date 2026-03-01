# -*- coding: utf-8 -*-
"""
Created on Sun Mar  1 10:14:17 2026

@author: Pc
"""
import tkinter as tk
from tkinter import messagebox, ttk
from database import (recuperer_medecins, recuperer_dispos_libres, prendre_rdv, 
                      recuperer_rdv_complets_patient, annuler_rdv_db, modifier_urgence_rdv)

class FenetrePatient:
    def __init__(self, parent, username):
        self.win = tk.Toplevel(parent)
        self.username = username
        self.win.geometry("600x700")
        self.win.title(f"Espace Patient : {username}")
        self.win.config(bg="#1abc9c")

        # Titre principal
        tk.Label(self.win, text="GESTION DE MES RENDEZ-VOUS", font=("Arial", 16, "bold"), 
                 bg="#1abc9c", fg="white").pack(pady=20)

        #ZONE DE RÉSERVATION
        frame_resa = tk.LabelFrame(self.win, text="Prendre un rendez-vous", padx=10, pady=10, bg="#ecf0f1")
        frame_resa.pack(padx=20, fill="x")

        tk.Label(frame_resa, text="1. Sélectionnez un médecin :", bg="#ecf0f1").pack(anchor="w")
        self.c_med = ttk.Combobox(frame_resa, state="readonly", width=50)
        self.c_med['values'] = [f"Dr {m[1]} {m[2]} ({m[3]})" for m in recuperer_medecins()]
        self.c_med.pack(pady=5)
        self.c_med.bind("<<ComboboxSelected>>", self.get_creneaux)

        tk.Label(frame_resa, text="2. Sélectionnez un créneau libre :", bg="#ecf0f1").pack(anchor="w")
        self.c_cre = ttk.Combobox(frame_resa, state="readonly", width=50)
        self.c_cre.pack(pady=5)

        self.u_var = tk.StringVar(value="Normal")
        tk.Checkbutton(frame_resa, text="C'est urgent !", variable=self.u_var, 
                       onvalue="URGENT", offvalue="Normal", bg="#ecf0f1").pack(pady=5)

        tk.Button(self.win, text="VALIDER LE RENDEZ-VOUS", bg="#2c3e50", fg="white", 
                  font=("Arial", 10, "bold"), command=self.save).pack(pady=10)

        #ZONE DE VISUALISATION
        tk.Label(self.win, text="Mes rendez-vous à venir :", bg="#1abc9c", fg="white", font=("Arial", 11, "bold")).pack(pady=10)
        
        self.lb_rdv = tk.Listbox(self.win, width=75, height=10, font=("Courier", 10))
        self.lb_rdv.pack(padx=20, pady=5)

        #BOUTONS D'ACTION
        frame_btns = tk.Frame(self.win, bg="#1abc9c")
        frame_btns.pack(pady=10)

        tk.Button(frame_btns, text="MODIFIER URGENCE", bg="#f39c12", fg="white", width=18, command=self.modifier).pack(side="left", padx=5)
        tk.Button(frame_btns, text="ANNULER LE RDV", bg="#c0392b", fg="white", width=18, command=self.annuler).pack(side="left", padx=5)

        self.charger_mes_rdv()

    def charger_mes_rdv(self):
        """Remplit la liste avec les RDV du patient"""
        self.lb_rdv.delete(0, tk.END)
        self.mes_rdvs = recuperer_rdv_complets_patient(self.username)
        for r in self.mes_rdvs:
            statut = "[URGENT]" if r[3] == "URGENT" else "[Normal]"
            txt = f"{statut:<10} | {r[1]} à {r[2]} | {r[0]}"
            self.lb_rdv.insert(tk.END, txt)
            if r[3] == "URGENT":
                self.lb_rdv.itemconfig(tk.END, fg="red")

    def get_creneaux(self, e):
        self.data_cre = recuperer_dispos_libres(self.c_med.get())
        self.c_cre['values'] = [f"{c[1]} à {c[2]}" for c in self.data_cre]

    def save(self):
        idx = self.c_cre.current()
        if idx != -1:
            c = self.data_cre[idx]
            prendre_rdv(self.username, self.c_med.get(), c[1], c[2], self.u_var.get(), c[0])
            messagebox.showinfo("Succès", "Rendez-vous confirmé !")
            self.charger_mes_rdv()
        else:
            messagebox.showwarning("Erreur", "Veuillez sélectionner un créneau")

    def modifier(self):
        """Change le statut d'urgence d'un RDV sélectionné"""
        try:
            index = self.lb_rdv.curselection()[0]
            rdv = self.mes_rdvs[index]
            modifier_urgence_rdv(self.username, rdv[1], rdv[2], rdv[0], self.u_var.get())
            messagebox.showinfo("Succès", "Urgence mise à jour")
            self.charger_mes_rdv()
        except IndexError:
            messagebox.showwarning("Sélection", "Sélectionnez un rendez-vous dans la liste")

    def annuler(self):
        """Annule le RDV et libère le créneau"""
        try:
            index = self.lb_rdv.curselection()[0]
            rdv = self.mes_rdvs[index]
            if messagebox.askyesno("Confirmation", "Annuler ce rendez-vous ?"):
                annuler_rdv_db(self.username, rdv[1], rdv[2], rdv[0])
                self.charger_mes_rdv()
        except IndexError:
            messagebox.showwarning("Sélection", "Sélectionnez un rendez-vous à annuler")