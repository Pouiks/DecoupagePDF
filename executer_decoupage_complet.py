#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exécution du découpage complet du fichier PDF
"""

import os
import sys
from datetime import datetime

def main():
    """Exécution du découpage complet"""
    
    print("✂️ DÉCOUPAGE COMPLET DU FICHIER PDF")
    print("=" * 50)
    print("⚠️  ATTENTION : Ce traitement va analyser les 7937 pages du PDF")
    print("⏱️  Temps estimé : 15-20 minutes")
    print("💾 Espace disque requis : ~2-3 GB pour les PDFs de sortie")
    
    # Vérifier que le fichier existe
    if not os.path.exists("2T24.pdf"):
        print("❌ Fichier 2T24.pdf non trouvé")
        return
    
    # Demander confirmation
    reponse = input("\n🤔 Voulez-vous continuer ? (o/N): ").lower().strip()
    if reponse not in ['o', 'oui', 'y', 'yes']:
        print("❌ Traitement annulé")
        return
    
    print(f"\n🚀 Début du traitement à {datetime.now().strftime('%H:%M:%S')}")
    print("📊 Progression disponible dans le fichier pdf_splitting.log")
    
    # Lancer le script principal
    os.system("python pdf_splitter.py")
    
    print(f"\n✅ Traitement terminé à {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    main()
