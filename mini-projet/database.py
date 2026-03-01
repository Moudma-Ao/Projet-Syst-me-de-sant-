import sqlite3

"""
   Base de donnée dans laquelle les données saisies par les utilisateurs sont recueillies
   y compris les données par défaut à savoir l'admin par défaut , le médecin par défaut
  et le patient par défaut.
"""
DB_NAME = "cabinet_medical.db"

"""Initialisation de la base de donnée"""
def initialiser_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    # Table Utilisateurs
    cur.execute("CREATE TABLE IF NOT EXISTS utilisateurs (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, role TEXT)")
    # Table Medecins
    cur.execute("CREATE TABLE IF NOT EXISTS medecins (id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT, prenom TEXT, specialite TEXT)")
    
    #ICI : Ajout de UNIQUE pour empêcher les doublons au niveau SQL
    cur.execute("""
        CREATE TABLE IF NOT EXISTS disponibilites (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            medecin_username TEXT, 
            date_dispo TEXT, 
            heure_dispo TEXT, 
            statut TEXT DEFAULT 'Libre',
            UNIQUE(medecin_username, date_dispo, heure_dispo)
        )
    """)
    
    #Table Rendez-vous
    cur.execute("CREATE TABLE IF NOT EXISTS rendez_vous (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_username TEXT, medecin_info TEXT, date_rdv TEXT, heure_rdv TEXT, urgence TEXT)")
    
    comptes = [("admin", "admin123", "Administrateur"), ("med", "med123", "Médecin"), ("pat", "pat123", "Patient")]
    for u, p, r in comptes:
        cur.execute("SELECT * FROM utilisateurs WHERE username=?", (u,))
        if not cur.fetchone():
            cur.execute("INSERT INTO utilisateurs (username, password, role) VALUES (?, ?, ?)", (u, p, r))
    conn.commit()
    conn.close()

def verifier_utilisateur(username, password, role):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM utilisateurs WHERE username=? AND password=? AND role=?", (username, password, role))
    res = cur.fetchone()
    conn.close()
    return res is not None

#FONCTIONS POUR L'ADMIN
def ajouter_medecin_avec_acces(nom, prenom, spec, pwd):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO utilisateurs (username, password, role) VALUES (?, ?, 'Médecin')", (nom, pwd))
        cur.execute("INSERT INTO medecins (nom, prenom, specialite) VALUES (?, ?, ?)", (nom, prenom, spec))
        conn.commit()
        return True
    except: return False
    finally: conn.close()

def recuperer_medecins():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, nom, prenom, specialite FROM medecins")
    data = cur.fetchall()
    conn.close()
    return data

def modifier_medecin(id_med, nom, prenom, spec):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE medecins SET nom=?, prenom=?, specialite=? WHERE id=?", (nom, prenom, spec, id_med))
    conn.commit()
    conn.close()

def supprimer_medecin_db(id_med):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT nom FROM medecins WHERE id=?", (id_med,))
    res = cur.fetchone()
    if res:
        nom_med = res[0]
        cur.execute("DELETE FROM utilisateurs WHERE username=? AND role='Médecin'", (nom_med,))
    cur.execute("DELETE FROM medecins WHERE id=?", (id_med,))
    conn.commit()
    conn.close()

#FONCTIONS POUR MEDECIN ET PATIENT

#MODIFICATION : Gestion stricte des doublons
def ajouter_dispo(username, date, heure):
    date = date.strip()
    heure = heure.strip()
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    #On vérifie si le créneau existe déjà
    cur.execute("SELECT * FROM disponibilites WHERE medecin_username=? AND date_dispo=? AND heure_dispo=?", 
                (username, date, heure))
    
    if cur.fetchone():
        conn.close()
        return False # Indique que le créneau existe déjà
    
    #Sinon on l'insère
    try:
        cur.execute("INSERT INTO disponibilites (medecin_username, date_dispo, heure_dispo) VALUES (?, ?, ?)", 
                    (username, date, heure))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def recuperer_dispos_libres(medecin_info):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    nom_med = medecin_info.split(" ")[1] 
    cur.execute("SELECT id, date_dispo, heure_dispo FROM disponibilites WHERE medecin_username = ? AND statut = 'Libre'", (nom_med,))
    res = cur.fetchall()
    conn.close()
    return res

def prendre_rdv(patient, medecin, date, heure, urgence, dispo_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO rendez_vous (patient_username, medecin_info, date_rdv, heure_rdv, urgence) VALUES (?, ?, ?, ?, ?)", (patient, medecin, date, heure, urgence))
    cur.execute("UPDATE disponibilites SET statut = 'Occupé' WHERE id = ?", (dispo_id,))
    conn.commit()
    conn.close()

def recuperer_rdv_medecin(username):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT patient_username, date_rdv, heure_rdv, urgence FROM rendez_vous WHERE medecin_info LIKE ?", (f"%{username}%",))
    res = cur.fetchall()
    conn.close()
    return res

def recuperer_rappels_patient(username):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT medecin_info, date_rdv, heure_rdv FROM rendez_vous WHERE patient_username = ?", (username,))
    res = cur.fetchall()
    conn.close()
    return res

def modifier_dispo(id_dispo, date, heure):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE disponibilites SET date_dispo=?, heure_dispo=? WHERE id=?", (date, heure, id_dispo))
    conn.commit()
    conn.close()

def supprimer_dispo(id_dispo):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM disponibilites WHERE id=?", (id_dispo,))
    conn.commit()
    conn.close()

def recuperer_toutes_dispos_medecin(username):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, date_dispo, heure_dispo, statut FROM disponibilites WHERE medecin_username = ?", (username,))
    res = cur.fetchall()
    conn.close()
    return res

#NOUVELLES FONCTIONS POUR LA GESTION PATIENT

def modifier_urgence_rdv(patient, date, heure, medecin, nouvelle_urgence):
    """Change le niveau d'urgence d'un RDV existant"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""UPDATE rendez_vous SET urgence=? 
                   WHERE patient_username=? AND date_rdv=? AND heure_rdv=? AND medecin_info=?""", 
                (nouvelle_urgence, patient, date, heure, medecin))
    conn.commit()
    conn.close()

def annuler_rdv_db(patient, date, heure, medecin_info):
    """Supprime le RDV et remet le créneau du médecin en 'Libre'"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    #On supprime le rendez-vous
    cur.execute("""DELETE FROM rendez_vous 
                   WHERE patient_username=? AND date_rdv=? AND heure_rdv=? AND medecin_info=?""", 
                (patient, date, heure, medecin_info))
    
    # On retrouve le nom du médecin pour libérer sa disponibilité
    # Le medecin_info est formaté comme : "Dr Nom Prenom (Spec)"
    nom_med = medecin_info.split(" ")[1]
    cur.execute("""UPDATE disponibilites SET statut='Libre' 
                   WHERE medecin_username=? AND date_dispo=? AND heure_dispo=?""", 
                (nom_med, date, heure))
    
    conn.commit()
    conn.close()

def recuperer_rdv_complets_patient(username):
    """Récupère tous les détails des RDV d'un patient (incluant l'urgence)"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT medecin_info, date_rdv, heure_rdv, urgence FROM rendez_vous WHERE patient_username = ?", (username,))
    res = cur.fetchall()
    conn.close()
    return res

#FONCTION D'INSCRIPTION

def enregistrer_patient(username, password):
    """Crée un nouveau compte patient s'il n'existe pas déjà"""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    try:
        # Le rôle est fixé à 'Patient' par sécurité
        cur.execute("INSERT INTO utilisateurs (username, password, role) VALUES (?, ?, 'Patient')", 
                    (username, password))
        conn.commit()
        return True # Inscription réussie
    except sqlite3.IntegrityError:
        return False # Le nom d'utilisateur existe déjà
    finally:
        conn.close()