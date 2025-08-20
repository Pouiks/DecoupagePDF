#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Découpeur de factures PDF - VERSION DÉVELOPPEMENT (500 pages)
"""

import PyPDF2
import re
import os
import csv
import shutil
from datetime import datetime
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# Configuration du logging SANS emojis pour éviter les erreurs d'encodage
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('rapports/pdf_splitting_dev.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

@dataclass
class Facture:
    """Structure de données pour une facture"""
    pages: List[int]  # Numéros des pages
    proprietaire: str
    lots: List[str]
    mois_facturation: str = "2T24"  # Deuxième trimestre 2024
    
    def generer_nom_fichier(self) -> str:
        """Génère le nom de fichier selon la nomenclature"""
        # Nettoyer le nom du propriétaire
        nom_clean = re.sub(r'[^\w\s-]', '', self.proprietaire)
        nom_clean = re.sub(r'\s+', '_', nom_clean.strip())
        nom_clean = nom_clean.replace('Cher_gestionnaire', '').strip('_')
        
        # Prendre le premier lot comme référence
        lot_principal = self.lots[0] if self.lots else "INCONNU"
        
        return f"{nom_clean}_{lot_principal}_{self.mois_facturation}.pdf"

class PDFSplitterDev:
    def __init__(self, pdf_path: str, max_pages: int = 500):
        self.pdf_path = pdf_path
        self.max_pages = max_pages
        self.factures = []
        self.anomalies = []
        self.pages_traitees = 0
        self.output_dir = "factures_decoupees_dev"
        self.rapports_dir = "rapports"
        
        # Nettoyer et créer les dossiers
        self.nettoyer_dossiers()
        self.creer_dossiers()
        
    def nettoyer_dossiers(self):
        """Nettoie les dossiers de sortie et rapports pour un nouveau test"""
        print("Nettoyage des dossiers precedents...")
        
        # Supprimer le dossier de PDFs s'il existe
        if os.path.exists(self.output_dir):
            shutil.rmtree(self.output_dir)
            print(f"  - Dossier {self.output_dir}/ supprime")
        
        # Nettoyer les anciens fichiers de dev dans rapports/ (sauf les logs actifs)
        if os.path.exists(self.rapports_dir):
            for fichier in os.listdir(self.rapports_dir):
                if 'dev' in fichier.lower() and not fichier.endswith('.log'):
                    try:
                        os.remove(os.path.join(self.rapports_dir, fichier))
                        print(f"  - Ancien fichier {fichier} supprime")
                    except PermissionError:
                        print(f"  - Impossible de supprimer {fichier} (en cours d'utilisation)")
    
    def creer_dossiers(self):
        """Crée les dossiers nécessaires"""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.rapports_dir, exist_ok=True)
        print(f"Dossiers crees: {self.output_dir}/ et {self.rapports_dir}/")
        
    def nettoyer_nom_proprietaire(self, text: str) -> Optional[str]:
        """Extrait et nettoie le nom du propriétaire"""
        patterns = [
            r"Résidence\s*:\s*([A-ZÀ-ÿ\s\-'&]+?)(?:\n|Montpellier)",
            r"Pour le compte de\s*:\s*\n?\s*([A-ZÀ-ÿ\s\-'&]+?)(?:\n|Montpellier)",
            r"GLOBAL EXPLOITATION\s*\n([A-ZÀ-ÿ\s\-'&]+?)\n",
            r"Résidence\s*:\s*([^\n]+)",
            r"Pour le compte de\s*:\s*([^\n]+)",
        ]
        
        for pattern in patterns:
            try:
                matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
                for match in matches:
                    nom = match.strip()
                    if (len(nom) > 2 and 
                        not nom.startswith('CS ') and
                        not nom.startswith('172 ') and
                        'GLOBAL EXPLOITATION' not in nom):
                        return nom
            except:
                continue
        return None
    
    def extraire_lots(self, text: str) -> List[str]:
        """Extrait les numéros de lots"""
        lots = []
        
        patterns = [
            r"des lots\s*[,:]\s*([0-9A-Z,\-]+)",
            r"Lot\s*:\s*([A-Z0-9\-]+)",
            r"Lot\s*[,:]\s*([A-Z0-9\-]+)",
            r"lot[s]?\s*[,:]\s*([A-Z0-9,\-\s]+)",
        ]
        
        for pattern in patterns:
            try:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if ',' in match:
                        lots_individuels = [lot.strip() for lot in match.split(',') if lot.strip()]
                        lots.extend(lots_individuels)
                    else:
                        lots.append(match.strip())
            except:
                continue
        
        # Nettoyer et valider
        lots_valides = []
        for lot in lots:
            if re.match(r'^[A-Z0-9\-]+$', lot, re.IGNORECASE) and len(lot) > 0:
                lots_valides.append(lot.upper())
        
        return list(set(lots_valides))
    
    def est_page_facture(self, text: str) -> bool:
        """Détermine si une page est une page de facture"""
        return "Facture émise par : GLOBAL EXPLOITATION" in text
    
    def analyser_page(self, page_text: str, page_num: int) -> Dict:
        """Analyse une page et extrait les informations"""
        return {
            'page': page_num,
            'est_facture': self.est_page_facture(page_text),
            'proprietaire': self.nettoyer_nom_proprietaire(page_text),
            'lots': self.extraire_lots(page_text),
            'texte': page_text
        }
    
    def grouper_pages_par_facture(self, pages_analysees: List[Dict]) -> List[Facture]:
        """Groupe les pages en factures cohérentes"""
        factures = []
        i = 0
        
        while i < len(pages_analysees):
            page = pages_analysees[i]
            
            # Ignorer les pages qui ne sont pas des factures
            if not page['est_facture']:
                i += 1
                continue
                
            # Vérifier si on a les informations nécessaires
            if not page['proprietaire'] or not page['lots']:
                self.anomalies.append({
                    'page': page['page'],
                    'type': 'Informations manquantes',
                    'proprietaire': page['proprietaire'] or 'INCONNU',
                    'lots': str(page['lots']),
                    'texte_debut': page['texte'][:200]
                })
                i += 1
                continue
            
            # Créer une nouvelle facture
            facture = Facture(
                pages=[page['page']],
                proprietaire=page['proprietaire'],
                lots=page['lots']
            )
            
            # Regarder les pages suivantes pour voir si elles appartiennent à la même facture
            j = i + 1
            while j < len(pages_analysees):
                page_suivante = pages_analysees[j]
                
                # Si c'est une nouvelle facture, on s'arrête
                if page_suivante['est_facture']:
                    break
                
                # Si c'est une page de continuation (même propriétaire)
                if (page_suivante['proprietaire'] and 
                    page_suivante['proprietaire'] == facture.proprietaire):
                    facture.pages.append(page_suivante['page'])
                    # Ajouter les nouveaux lots s'il y en a
                    if page_suivante['lots']:
                        facture.lots.extend(page_suivante['lots'])
                        facture.lots = list(set(facture.lots))  # Supprimer doublons
                elif not page_suivante['proprietaire'] and not page_suivante['lots']:
                    # Page possiblement liée (continuation sans infos)
                    facture.pages.append(page_suivante['page'])
                else:
                    # Page différente, on s'arrête
                    break
                
                j += 1
            
            factures.append(facture)
            i = j
        
        return factures
    
    def creer_pdf_facture(self, facture: Facture, pdf_reader: PyPDF2.PdfReader) -> bool:
        """Crée un fichier PDF pour une facture"""
        try:
            pdf_writer = PyPDF2.PdfWriter()
            
            # Ajouter toutes les pages de la facture
            for page_num in facture.pages:
                if page_num <= len(pdf_reader.pages):
                    pdf_writer.add_page(pdf_reader.pages[page_num - 1])  # -1 car 0-indexé
            
            # Générer le nom de fichier
            nom_fichier = facture.generer_nom_fichier()
            chemin_fichier = os.path.join(self.output_dir, nom_fichier)
            
            # Éviter les doublons en ajoutant un suffixe
            compteur = 1
            chemin_original = chemin_fichier
            while os.path.exists(chemin_fichier):
                nom_base = chemin_original.replace('.pdf', '')
                chemin_fichier = f"{nom_base}_v{compteur}.pdf"
                compteur += 1
            
            # Sauvegarder le PDF
            with open(chemin_fichier, 'wb') as output_file:
                pdf_writer.write(output_file)
            
            logging.info(f"PDF cree: {nom_fichier} ({len(facture.pages)} pages)")
            return True
            
        except Exception as e:
            self.anomalies.append({
                'page': facture.pages[0] if facture.pages else 0,
                'type': 'Erreur creation PDF',
                'proprietaire': facture.proprietaire,
                'lots': str(facture.lots),
                'erreur': str(e)
            })
            logging.error(f"Erreur creation PDF pour {facture.proprietaire}: {e}")
            return False
    
    def traiter_pdf(self):
        """Traite le PDF principal et crée les fichiers individuels"""
        logging.info(f"DEBUT du decoupage - VERSION DEV (max {self.max_pages} pages)")
        logging.info(f"Fichier: {self.pdf_path}")
        
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                pages_a_traiter = min(self.max_pages, total_pages)
                
                logging.info(f"Pages totales: {total_pages}")
                logging.info(f"Pages a traiter: {pages_a_traiter}")
                
                # Étape 1: Analyser les pages
                logging.info("Analyse des pages...")
                pages_analysees = []
                
                for page_num in range(pages_a_traiter):
                    if (page_num + 1) % 100 == 0:
                        logging.info(f"  Analyse {page_num + 1}/{pages_a_traiter} pages")
                        print(f"  Analyse {page_num + 1}/{pages_a_traiter} pages")
                    
                    try:
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text:
                            self.pages_traitees += 1
                            analyse = self.analyser_page(text, page_num + 1)
                            pages_analysees.append(analyse)
                        else:
                            self.anomalies.append({
                                'page': page_num + 1,
                                'type': 'Texte non extractible',
                                'proprietaire': 'INCONNU',
                                'lots': '[]',
                                'texte_debut': ''
                            })
                    except Exception as e:
                        self.anomalies.append({
                            'page': page_num + 1,
                            'type': f'Erreur extraction: {str(e)}',
                            'proprietaire': 'INCONNU',
                            'lots': '[]',
                            'texte_debut': ''
                        })
                
                # Étape 2: Grouper en factures
                logging.info("Regroupement en factures...")
                print("Regroupement en factures...")
                self.factures = self.grouper_pages_par_facture(pages_analysees)
                logging.info(f"{len(self.factures)} factures identifiees")
                print(f"{len(self.factures)} factures identifiees")
                
                # Étape 3: Créer les PDFs individuels
                logging.info("Creation des PDFs individuels...")
                print("Creation des PDFs individuels...")
                pdfs_crees = 0
                
                for i, facture in enumerate(self.factures, 1):
                    if i % 50 == 0:
                        logging.info(f"  Traite {i}/{len(self.factures)} factures")
                        print(f"  Traite {i}/{len(self.factures)} factures")
                    
                    if self.creer_pdf_facture(facture, pdf_reader):
                        pdfs_crees += 1
                
                logging.info(f"{pdfs_crees} PDFs crees avec succes")
                print(f"{pdfs_crees} PDFs crees avec succes")
                
        except Exception as e:
            logging.error(f"Erreur critique: {e}")
            self.anomalies.append({
                'page': 0,
                'type': f'Erreur critique: {str(e)}',
                'proprietaire': 'INCONNU',
                'lots': '[]',
                'texte_debut': ''
            })
    
    def generer_rapports(self):
        """Génère les rapports dans le dossier rapports/"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Rapport d'anomalies
        fichier_anomalies = os.path.join(self.rapports_dir, f"rapport_anomalies_dev_{timestamp}.csv")
        with open(fichier_anomalies, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['page', 'type_anomalie', 'proprietaire', 'lots', 'details', 'texte_debut'])
            
            for anomalie in self.anomalies:
                writer.writerow([
                    anomalie.get('page', ''),
                    anomalie.get('type', ''),
                    anomalie.get('proprietaire', ''),
                    anomalie.get('lots', ''),
                    anomalie.get('erreur', ''),
                    anomalie.get('texte_debut', '')[:300]  # Limiter la longueur
                ])
        
        # Résumé du traitement
        fichier_resume = os.path.join(self.rapports_dir, f"resume_traitement_dev_{timestamp}.csv")
        with open(fichier_resume, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['Metrique', 'Valeur'])
            writer.writerow(['Version', 'DEVELOPPEMENT'])
            writer.writerow(['Fichier traite', self.pdf_path])
            writer.writerow(['Pages analysees', self.pages_traitees])
            writer.writerow(['Max pages (limite dev)', self.max_pages])
            writer.writerow(['Factures identifiees', len(self.factures)])
            writer.writerow(['PDFs crees', len([f for f in os.listdir(self.output_dir) if f.endswith('.pdf')])])
            writer.writerow(['Anomalies detectees', len(self.anomalies)])
            writer.writerow(['Timestamp', timestamp])
        
        return fichier_anomalies, fichier_resume

def main():
    """Fonction principale - VERSION DÉVELOPPEMENT"""
    pdf_file = "2T24.pdf"
    
    if not os.path.exists(pdf_file):
        print(f"Fichier {pdf_file} non trouve")
        return
    
    print("=" * 60)
    print("DECOUPEUR DE FACTURES PDF - VERSION DEVELOPPEMENT")
    print("=" * 60)
    print("LIMITE: 500 pages pour tests rapides")
    print("NETTOYAGE: Suppression automatique des anciens tests")
    print("=" * 60)
    
    # Traiter seulement 500 pages pour le développement
    splitter = PDFSplitterDev(pdf_file, max_pages=500)
    splitter.traiter_pdf()
    
    rapport_anomalies, resume = splitter.generer_rapports()
    
    print(f"\n" + "="*50)
    print(f"RESUME DU DECOUPAGE DEV:")
    print(f"="*50)
    print(f"Pages analysees: {splitter.pages_traitees}")
    print(f"Factures identifiees: {len(splitter.factures)}")
    print(f"PDFs crees: {len([f for f in os.listdir(splitter.output_dir) if f.endswith('.pdf')])}")
    print(f"Anomalies detectees: {len(splitter.anomalies)}")
    print(f"\nDossier de sortie: {splitter.output_dir}/")
    print(f"Rapport d'anomalies: {rapport_anomalies}")
    print(f"Resume: {resume}")
    
    if splitter.anomalies:
        print(f"\nATTENTION: Consultez le rapport d'anomalies pour ameliorer le traitement")
    
    print(f"\nDECOUPAGE DEV TERMINE !")

if __name__ == "__main__":
    main()
