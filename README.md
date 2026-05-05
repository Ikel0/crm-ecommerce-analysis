# CRM E-commerce Analytics — Pipeline Python & Segmentation RFM

> Analyse complète d'un dataset e-commerce : pipeline de données client, segmentation comportementale par K-Means, calcul des KPIs CRM et dashboard interactif.

---

## Aperçu

Ce projet simule une mission Data Analyst CRM de bout en bout :

1. **Pipeline SQL/Python** — nettoyage, transformation et agrégation des transactions e-commerce brutes en table client analytique
2. **Segmentation RFM** — scoring Récence / Fréquence / Montant + clustering K-Means (Scikit-learn)
3. **KPIs CRM** — rétention, churn, CLV, performance campagne par segment
4. **Dashboard interactif** — visualisation HTML/JS (sans dépendance lourde, compatible GitHub Pages)

---

## Structure du projet

```
crm-ecommerce-analysis/
├── src/
│   ├── pipeline.py              # Nettoyage & transformation des transactions
│   ├── segmentation.py          # Scoring RFM + K-Means clustering
│   ├── kpis.py                  # Calcul des KPIs CRM
│   └── generate_sample_data.py  # Générateur de données synthétiques
├── dashboard/
│   └── index.html               # Dashboard CRM interactif
├── data/
│   ├── raw/                     # Données brutes (ignorées par git)
│   └── processed/               # Données transformées (ignorées par git)
├── run_all.py                   # Entrypoint complet
├── requirements.txt
└── .gitignore
```

---

## Lancer le projet

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Exécuter le pipeline complet (données synthétiques générées automatiquement)
```bash
python run_all.py
```

### 3. Avec vos propres données (format UCI Online Retail)
```bash
python run_all.py data/raw/votre_fichier.csv
```

### 4. Ouvrir le dashboard
```
dashboard/index.html  →  ouvrir dans un navigateur
```

---

## Pipeline détaillé

### `src/pipeline.py` — Nettoyage & transformation

| Étape | Description |
|-------|-------------|
| Load | Lecture CSV avec parsing des dates |
| Clean | Suppression nulls, commandes annulées (préfixe `C`), quantités/prix négatifs, doublons |
| Transform | Agrégation par `CustomerID` : récence, fréquence, montant, AOV, CLV proxy |

### `src/segmentation.py` — Segmentation RFM

- **Scoring quintile** (1-5) sur chaque dimension R, F, M
- **K-Means clustering** avec sélection automatique de k par score de silhouette
- **Labels métier** : Champions · Loyal Customers · At-Risk · Dormant · New Customers · Potential Loyalists · Price-Sensitive · Promising
- **Flag churn** : inactivité > 180 jours

### `src/kpis.py` — KPIs CRM

| KPI | Définition |
|-----|-----------|
| Retention rate | % clients actifs (récence ≤ 90j) |
| Churn rate | % clients inactifs (récence > 180j) |
| CLV proxy | Fréquence × Montant total |
| Open rate / CTR / Conversion | Benchmarks campagne par segment |

---

## Segments RFM

| Segment | Profil | Stratégie recommandée |
|---------|--------|----------------------|
| **Champions** | Récents, fréquents, gros panier | Programme VIP, parrainage |
| **Loyal Customers** | Fréquents, panier solide | Offres fidélité, upsell |
| **Potential Loyalists** | Récents, potentiel fort | Nurture, cross-sell |
| **New Customers** | Première commande récente | Onboarding automatisé |
| **At-Risk** | Anciens bons clients, inactifs | Win-back urgent |
| **Dormant** | Très longue inactivité | Réactivation ou suppression liste |
| **Price-Sensitive** | Actifs mais faible panier | Promotions ciblées |
| **Promising** | Récents, historique limité | Activation progressive |

---

## Dashboard

Le dashboard `dashboard/index.html` est 100% statique (HTML + Chart.js via CDN).

**Visualisations incluses :**
- KPIs globaux (rétention, churn, CLV, revenu)
- Répartition des segments (doughnut)
- Revenu par segment (bar chart horizontal)
- Performance campagne par segment (grouped bar)
- CLV moyen par segment
- Table analytique complète avec mini-barres
- Recommandations d'activation par segment

**Déploiement GitHub Pages :**
```
Settings → Pages → Source : main / dashboard/
```

---

## Dataset

Ce projet utilise le format [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail).  
En l'absence du fichier, le module `generate_sample_data.py` génère automatiquement des données synthétiques réalistes (1 500 clients, ~15 000 transactions).

---

## Stack technique

`Python 3.10+` · `Pandas` · `NumPy` · `Scikit-learn` · `Chart.js`

---

## Auteur

**Ikel Ouedraogo** — Data Analyst · CRM & Marketing Data  
[ikel0.github.io](https://ikel0.github.io) · [LinkedIn](https://linkedin.com/in/ikel-ouedraogo)
