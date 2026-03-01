import tkinter as tk
from tkinter import messagebox
from database import verifier_utilisateur, enregistrer_patient
from Administrateur import FenetreAdmin
from Medecin import FenetreMedecin
from Patient import FenetrePatient

class MenuPrincipal:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cabinet Médical - Connexion")
        self.root.geometry("400x550")
        self.root.config(bg="#f0f2f5")

        #TITRE
        tk.Label(self.root, text="BIENVENUE", font=("Arial", 20, "bold"), 
                 fg="#2c3e50", bg="#f0f2f5").pack(pady=20)

        #FORMULAIRE DE CONNEXION
        frame_login = tk.LabelFrame(self.root, text="Connexion", padx=20, pady=20, bg="white")
        frame_login.pack(padx=30, fill="x")

        tk.Label(frame_login, text="Identifiant :", bg="white").pack(anchor="w")
        self.ent_user = tk.Entry(frame_login)
        self.ent_user.pack(fill="x", pady=5)

        tk.Label(frame_login, text="Mot de passe :", bg="white").pack(anchor="w")
        self.ent_pass = tk.Entry(frame_login, show="*")
        self.ent_pass.pack(fill="x", pady=5)

        tk.Label(frame_login, text="Votre rôle :", bg="white").pack(anchor="w")
        self.role_var = tk.StringVar(value="Patient")
        roles = ["Administrateur", "Médecin", "Patient"]
        self.menu_role = tk.OptionMenu(frame_login, self.role_var, *roles)
        self.menu_role.pack(fill="x", pady=10)

        tk.Button(self.root, text="SE CONNECTER", bg="#3498db", fg="white", font=("bold"),
                  command=self.action_connexion, height=2).pack(pady=15, padx=30, fill="x")

        #ZONE D'INSCRIPTION
        tk.Frame(self.root, height=2, bd=1, relief="sunken", bg="#bdc3c7").pack(fill="x", padx=50, pady=10)
        
        tk.Label(self.root, text="Nouveau patient ? Inscrivez-vous d'abord :", 
                 font=("Arial", 9, "italic"), fg="#7f8c8d", bg="#f0f2f5").pack()
        
        tk.Button(self.root, text="CRÉER UN COMPTE PATIENT", bg="#2ecc71", fg="white", 
                  command=self.ouvrir_inscription).pack(pady=10, padx=50, fill="x")

        self.root.mainloop()

    def action_connexion(self):
        u, p, r = self.ent_user.get(), self.ent_pass.get(), self.role_var.get()
        if verifier_utilisateur(u, p, r):
            if r == "Administrateur": FenetreAdmin(self.root, u)
            elif r == "Médecin": FenetreMedecin(self.root, u)
            else: FenetrePatient(self.root, u)
        else:
            messagebox.showerror("Erreur", "Identifiant ou mot de passe incorrect")

    def ouvrir_inscription(self):
        """Ouvre une fenêtre pour créer un compte patient"""
        self.win_insc = tk.Toplevel(self.root)
        self.win_insc.title("Inscription Patient")
        self.win_insc.geometry("300x300")
        self.win_insc.config(bg="#ecf0f1")

        tk.Label(self.win_insc, text="CRÉER VOTRE COMPTE", font=("bold", 12), bg="#ecf0f1").pack(pady=10)

        tk.Label(self.win_insc, text="Choisissez un identifiant :", bg="#ecf0f1").pack()
        self.new_user = tk.Entry(self.win_insc)
        self.new_user.pack(pady=5)

        tk.Label(self.win_insc, text="Choisissez un mot de passe :", bg="#ecf0f1").pack()
        self.new_pass = tk.Entry(self.win_insc, show="*")
        self.new_pass.pack(pady=5)

        tk.Button(self.win_insc, text="VALIDER L'INSCRIPTION", bg="#27ae60", fg="white",
                  command=self.valider_inscription).pack(pady=20)

    def valider_inscription(self):
        u, p = self.new_user.get(), self.new_pass.get()
        if u and p:
            if enregistrer_patient(u, p):
                messagebox.showinfo("Succès", f"Compte créé ! Vous pouvez maintenant vous connecter en tant que {u}")
                self.win_insc.destroy()
            else:
                messagebox.showerror("Erreur", "Ce nom d'utilisateur est déjà pris.")
        else:
            messagebox.showwarning("Champs vides", "Veuillez remplir tous les champs.")

if __name__ == "__main__":
    from database import initialiser_db
    initialiser_db()
    MenuPrincipal()