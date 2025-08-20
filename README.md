# Découpeur de Factures PDF Trimestrielles

## Description
Ce projet découpe le fichier PDF `2T24.pdf` contenant les factures trimestrielles en fichiers PDF individuels pour chaque facture/lot.

**Fonctionnalités :**
- Découpage automatique par facture/propriétaire
- Regroupement intelligent des pages liées (même propriétaire + même lot)
- Nomenclature standardisée : `Nom_Prenom_numerodulot_mois_facturation.pdf`
- Rapport détaillé des anomalies pour amélioration itérative

## Installation

```bash
pip install PyPDF2==3.0.1
python executer_decoupage_complet.py
```

**Pour un traitement direct :**
```bash
python pdf_splitter.py
```

## Fonctionnalités

### Découpage intelligent
- **Détection automatique** des pages de factures via l'en-tête "GLOBAL EXPLOITATION"
- **Extraction des propriétaires** via patterns multiples (Résidence, Pour le compte de, etc.)
- **Identification des lots** : formats variés (A605, B215, F-12, 2077, 10087, etc.)
- **Regroupement des pages** : même propriétaire + même lot = même PDF

### Gestion des cas spéciaux
- Factures sur plusieurs pages consécutives
- Lots multiples dans une même facturation (209,413,414)
- Pages de continuation sans en-tête
- Ajouts de facturation ("Lot : NUMERO")

## Structure de sortie

### Dossier `factures_decoupees/`
Contient tous les PDFs individuels avec la nomenclature :
```
Nom_Prenom_numerodulot_mois_facturation.pdf
```

**Exemples :**
- `ALBERT_THOMAS_218_2T24.pdf`
- `COTE_RAMBLA_103_2T24.pdf`
- `KAMPUS_B401_2T24.pdf`

### Rapports générés
1. `rapport_anomalies_TIMESTAMP.csv` - **Détail des erreurs** pour correction itérative
2. `resume_traitement_TIMESTAMP.csv` - **Synthèse** du traitement
3. `pdf_splitting.log` - **Log détaillé** du processus

## Structure du rapport d'anomalies

| Colonne | Description |
|---------|-------------|
| page | Numéro de page avec anomalie |
| type_anomalie | Type d'erreur (Informations manquantes, Erreur création PDF, etc.) |
| proprietaire | Nom du propriétaire (si trouvé) |
| lots | Liste des lots identifiés |
| details | Détails de l'erreur |
| texte_debut | Extrait du texte de la page |

## Utilisation du rapport d'anomalies

**Pour corriger les erreurs :**
1. Copiez le contenu du rapport d'anomalies
2. Collez-le lors de la prochaine itération
3. Le système s'améliorera automatiquement en analysant les patterns d'erreur

## Résumé du traitement
Le script affiche :
- Pages analysées
- Factures identifiées  
- PDFs créés avec succès
- Anomalies détectées
