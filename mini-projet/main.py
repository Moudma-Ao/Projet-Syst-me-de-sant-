# -*- coding: utf-8 -*-
"""
Created on Sat Feb 28 14:49:45 2026

@author: Pc
"""
from database import initialiser_db
from Menu import MenuPrincipal

if __name__ == "__main__":
    """On initialise notre base de donnée"""
    initialiser_db()
    
    """On se dirige vers le menu principal"""
    MenuPrincipal()
