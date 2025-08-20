# 🛠️ GUIDE DE DÉVELOPPEMENT

## 🚀 Scripts disponibles

### Pour le développement (tests rapides)
```bash
python pdf_splitter_dev.py
```
- **Limite**: 500 pages seulement
- **Nettoyage automatique** des anciens tests
- **Rapports**: dans `rapports/` avec suffixe `_dev`
- **Sortie**: `factures_decoupees_dev/`

### Pour la production (fichier complet)
```bash
python pdf_splitter.py
```
- **Traitement complet**: 7937 pages
- **Sortie**: `factures_decoupees/`
- **Durée**: ~15-20 minutes

### Avec interface utilisateur
```bash
python executer_decoupage_complet.py
```
- Demande confirmation avant traitement
- Affiche temps estimé et espace disque

## 🧹 Nettoyage

### Nettoyage automatique
Le script de développement nettoie automatiquement :
- Dossier `factures_decoupees_dev/` 
- Anciens rapports de dev (sauf logs actifs)

### Nettoyage manuel
```bash
python nettoyer_tests.py
```
Supprime tous les fichiers de test et dossiers temporaires.

## 📁 Structure des dossiers

```
splitpdf/
├── 2T24.pdf                          # Fichier source
├── pdf_splitter_dev.py               # Version développement (500 pages)
├── pdf_splitter.py                   # Version production (complet)
├── executer_decoupage_complet.py     # Interface utilisateur
├── nettoyer_tests.py                 # Nettoyage manuel
├── factures_decoupees_dev/           # PDFs de test (auto-nettoyé)
├── factures_decoupees/               # PDFs finaux
└── rapports/                         # Tous les logs et rapports
    ├── *_dev_*.csv                   # Rapports de développement
    ├── *.csv                         # Rapports de production
    └── *.log                         # Logs détaillés
```

## 🔄 Workflow de développement

1. **Développer/tester** : `python pdf_splitter_dev.py`
2. **Analyser les résultats** : Consulter `rapports/rapport_anomalies_dev_*.csv`
3. **Nettoyer si besoin** : `python nettoyer_tests.py`
4. **Répéter** jusqu'à satisfaction
5. **Production** : `python pdf_splitter.py`

## 📊 Métriques de test

### Résultats attendus (500 pages)
- **~376 factures** identifiées
- **~376 PDFs** créés
- **0 anomalie** (objectif)
- **Temps**: ~10-15 secondes

### Types de factures testées
- **ALBERT_THOMAS** - Lots simples
- **PARC_AVENUE** - Lots avec préfixes (C406, D506)
- **JARDINS_DE_PASTEUR** - Lots numériques
- **PALO_ALTO** - Lots alphanumériques
- **LE_LOGIS** - Formats variés
- **LE_VINCI** - Lots avec tirets (F1-3, H0-10)

## 🐛 Débogage

### Problèmes courants

1. **Erreurs d'encodage Unicode**
   - ✅ **Résolu** : Suppression des emojis du logging
   - Logs sauvés en UTF-8

2. **Fichiers en cours d'utilisation**
   - Le nettoyage ignore les fichiers verrouillés
   - Fermer les éditeurs/visualiseurs PDF

3. **Permissions insuffisantes**
   - Exécuter en tant qu'administrateur si nécessaire
   - Vérifier les droits sur les dossiers

### Analyse des anomalies

Le fichier `rapports/rapport_anomalies_dev_*.csv` contient :
- **page** : Numéro de page problématique
- **type_anomalie** : Type d'erreur
- **proprietaire** : Nom extrait (si trouvé)
- **lots** : Lots extraits (si trouvés)
- **details** : Détails de l'erreur
- **texte_debut** : Extrait du texte pour analyse

## 🎯 Objectifs de qualité

- **Taux d'extraction nom** : >95%
- **Taux d'extraction lots** : >95%
- **Anomalies** : <5%
- **Temps traitement dev** : <30 secondes
- **Temps traitement prod** : <25 minutes

## 📈 Amélioration continue

1. **Analyser les anomalies** récurrentes
2. **Ajouter de nouveaux patterns** d'extraction
3. **Tester sur échantillon** avec `pdf_splitter_dev.py`
4. **Valider en production** avec `pdf_splitter.py`
5. **Documenter les améliorations**
