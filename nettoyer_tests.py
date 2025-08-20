#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de nettoyage pour les tests de développement
"""

import os
import shutil
from datetime import datetime

def nettoyer_tests():
    """Nettoie tous les fichiers de test et dossiers temporaires"""
    
    print("🧹 NETTOYAGE DES TESTS DE DÉVELOPPEMENT")
    print("=" * 50)
    
    dossiers_a_supprimer = [
        "factures_decoupees_dev",
        "test_factures_decoupees"
    ]
    
    fichiers_dev_a_supprimer = []
    
    # Nettoyer les dossiers de PDFs de test
    for dossier in dossiers_a_supprimer:
        if os.path.exists(dossier):
            try:
                shutil.rmtree(dossier)
                print(f"✅ Dossier {dossier}/ supprimé")
            except Exception as e:
                print(f"❌ Erreur suppression {dossier}/: {e}")
        else:
            print(f"ℹ️  Dossier {dossier}/ n'existe pas")
    
    # Nettoyer les fichiers de développement dans rapports/
    if os.path.exists("rapports"):
        fichiers_supprimes = 0
        for fichier in os.listdir("rapports"):
            if any(mot in fichier.lower() for mot in ['dev', 'echantillon', 'test']):
                try:
                    chemin_fichier = os.path.join("rapports", fichier)
                    # Ne pas supprimer les logs actifs
                    if not (fichier.endswith('.log') and os.path.getsize(chemin_fichier) == 0):
                        os.remove(chemin_fichier)
                        fichiers_supprimes += 1
                        print(f"✅ Fichier {fichier} supprimé")
                except PermissionError:
                    print(f"⚠️  Fichier {fichier} en cours d'utilisation (ignoré)")
                except Exception as e:
                    print(f"❌ Erreur suppression {fichier}: {e}")
        
        if fichiers_supprimes == 0:
            print("ℹ️  Aucun fichier de test à supprimer dans rapports/")
    
    # Nettoyer les fichiers temporaires à la racine
    fichiers_temp = [
        "test_echantillon.py",
        "test_decoupage.py", 
        "test_creation_pdf.py",
        "pdf_splitter_echantillon.py"
    ]
    
    for fichier in fichiers_temp:
        if os.path.exists(fichier):
            try:
                os.remove(fichier)
                print(f"✅ Fichier temporaire {fichier} supprimé")
            except Exception as e:
                print(f"❌ Erreur suppression {fichier}: {e}")
    
    print(f"\n🎯 Nettoyage terminé à {datetime.now().strftime('%H:%M:%S')}")
    print("✨ Prêt pour de nouveaux tests !")

def main():
    """Fonction principale avec confirmation"""
    
    reponse = input("🤔 Voulez-vous nettoyer tous les fichiers de test ? (o/N): ").lower().strip()
    if reponse not in ['o', 'oui', 'y', 'yes']:
        print("❌ Nettoyage annulé")
        return
    
    nettoyer_tests()

if __name__ == "__main__":
    main()
