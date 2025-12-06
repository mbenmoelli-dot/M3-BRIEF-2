# Rapport d’analyse des nouveaux fichiers – Brief 2 FastIA

## 1. Contexte

Dans la continuité du Module 2 et du Module 3, FastIA souhaite enrichir ses modèles d’IA en intégrant une **nouvelle source de données** plus complète.  
L’objectif du Brief 2 est :

- d’analyser les **nouvelles colonnes** et la qualité des données reçues ;  
- de décider quels attributs intégrer (ou exclure) pour des raisons **techniques** et **éthiques** ;  
- de **faire évoluer le schéma relationnel existant** via une migration Alembic ;  
- de préparer ces nouvelles données pour qu’elles soient utilisables immédiatement par la base et l’API existantes.

Le fichier principal étudié est :

> `data-all-complete-684bf9cd92797851623245-1-692db972733a4917746473.csv`

Il contient 10 000 lignes et 22 colonnes.

---

## 2. Description des colonnes

Colonnes présentes dans le fichier :

- Identifiants : `nom`, `prenom`  
- Démographie : `age`, `sexe`, `region`, `nationalité_francaise`  
- Mode de vie : `sport_licence`, `smoker`, `situation_familiale`  
- Niveau : `niveau_etude`  
- Données physiques : `taille`, `poids`  
- Données socio-économiques : `revenu_estime_mois`, `quotient_caf`, `nb_enfants`  
- Crédits : `historique_credits`, `score_credit`, `loyer_mensuel`, `montant_pret`  
- Compte : `date_creation_compte`  
- Cible : `risque_personnel`  
- Nouvelle donnée sensible : `orientation_sexuelle`

### 2.1. Nouvelles colonnes par rapport au Module 2

Par rapport au jeu de données initial du Module 2, on note l’apparition de 3 colonnes supplémentaires :

- `orientation_sexuelle` → **variable hautement sensible** (donnée personnelle à forte protection légale).  
- `nb_enfants` → information socio-familiale.  
- `quotient_caf` → indicateur socio-économique relatif aux ressources / aides.

Ces colonnes sont au cœur du Brief 2, car elles interrogent à la fois :  

- la **qualité** de la donnée,  
- et la **légitimité éthique et juridique** de leur utilisation.

---

## 3. Analyse de la qualité des données

### 3.1. Types et format

- `age`, `nb_enfants` : entiers, parfois avec des valeurs extrêmes.  
- `quotient_caf`, `revenu_estime_mois`, `historique_credits`, `score_credit`, `loyer_mensuel`, `montant_pret` : variables numériques continues.  
- `date_creation_compte` : chaîne de caractères au format date, à parser.  
- `sexe`, `sport_licence`, `smoker`, `situation_familiale`, `orientation_sexuelle`, `region`, `niveau_etude` : chaînes catégorielles.

### 3.2. Valeurs manquantes et incohérences

Une analyse avec Pandas (`df.isna().mean()`) montre :

- des valeurs manquantes sur :  
  - `historique_credits`  
  - `score_credit`  
  - `quotient_caf`  
  - `nb_enfants`  
- des dates `date_creation_compte` invalides ou manquantes → à convertir en `NaT` puis imputées/ignorées.  
- certains `loyer_mensuel` ou `montant_pret` à 0 ou négatifs, considérés comme **incohérents** → rebasculés en NA avant imputation.

### 3.3. Outliers

Les distributions de :

- `age`, `poids`, `taille`  
- `revenu_estime_mois`, `quotient_caf`, `montant_pret`, `loyer_mensuel`  

présentent des valeurs extrêmes. Les choix faits :

- corriger les valeurs forcément impossibles (ex. `poids < 30kg`) en NaN ;  
- limiter les corrections agressives pour ne pas appauvrir le jeu de données ;  
- laisser la normalisation absorber une partie de la variabilité.

---

## 4. Analyse éthique des nouveaux attributs

### 4.1. `orientation_sexuelle`

- Donnée **hautement sensible**, potentiellement discriminante.  
- Aucune plus-value métier clairement justifiée pour la prédiction de `risque_personnel`.  
- Utilisation d’une telle donnée dans un modèle de crédit ou d’évaluation du risque pourrait être contraire aux principes de non-discrimination et au RGPD (art. 9).  

👉 **Décision** : la colonne `orientation_sexuelle` est **totalement exclue** :  
- non stockée en base,  
- non exposée via l’API,  
- non utilisée pour l’entraînement des modèles.

### 4.2. `nationalité_francaise`

- Déjà considérée comme sensible en Module 2.  
- Potentiel vecteur de discrimination indirecte (origine, statut).  

👉 **Décision** : la colonne n’est pas conservée, en cohérence avec les choix précédents.

### 4.3. `nb_enfants` et `quotient_caf`

- `nb_enfants` : indicateur de charge familiale, à manier avec prudence (risque de biais socio-économiques).  
- `quotient_caf` : indicateur de niveau de ressources, potentiellement corrélé à la précarité.

👉 **Choix** :

- colonnes conservées mais isolées dans une **table séparée** (`record_extra`) ;  
- documentées comme variables à risque de biais ;  
- intégration possible dans certains modèles, sous réserve d’analyses d’équité/fairness.

---

## 5. Décisions techniques de nettoyage

### 5.1. Colonnes supprimées

- `nom`, `prenom` (identifiants directs)  
- `sexe`  
- `nationalite_francaise` / `nationalité_francaise`  
- `orientation_sexuelle`  
- `date_creation_compte` (remplacée par une dérivée : ancienneté)

### 5.2. Colonnes transformées

- `date_creation_compte` ➜ `anciennete_compte_jours`  
- `niveau_etude` ➜ encodage ordinal (`aucun`, `bac`, `bac+2`, `master`, `doctorat`) puis `.cat.codes`  
- `historique_credits` et `score_credit` ➜ colonnes `_missing` pour garder une trace des NaN initiaux  
- variables numériques ➜ imputation par médiane, puis normalisation (StandardScaler) pour la table `records`

### 5.3. Traitement de `nb_enfants` et `quotient_caf`

- conversion en types numériques (int / float) ;  
- valeurs négatives rebasculées en NaN ;  
- imputation par médiane pour disposer d’une base complète ;  
- stockage **sans normalisation** dans la nouvelle table `record_extra` (le modèle pourra les normaliser à la volée si besoin).

---

## 6. Évolution du schéma de base

Schéma final :

- Table `records` (inchangée) :  
  - id, age, niveau_etude, revenu_estime_mois, historique_credits, score_credit,  
    loyer_mensuel, montant_pret, anciennete_compte_jours,  
    historique_credits_missing, score_credit_missing, risque_personnel.

- Nouvelle table `record_extra` :  
  - id, record_id (FK vers records.id, relation 1–1), nb_enfants, quotient_caf.

Cette évolution :

- respecte les données existantes (aucune suppression) ;  
- maintient la compatibilité de l’API `/records` ;  
- rend explicite la séparation entre noyau de features et informations socio-éco complémentaires.

---

## 7. Intégration dans le pipeline et la base

Le nouveau pipeline `preprocess_raw_to_ethique_and_extra` :

- prend en entrée le fichier CSV complet ;  
- renvoie deux DataFrame : `df_records` (pour la table `records`) et `df_extra` (pour `record_extra`).

Le script `ml/import_data.py` :

- insère les lignes de `df_records` dans `records` ;  
- crée et associe un `RecordExtra` pour chaque `Record` à partir de `df_extra`.

Les migrations Alembic ajoutent la table `record_extra` **sans supprimer** les données existantes.

---

## 8. Conclusion

Cette analyse des fichiers reçus pour le Brief 2 permet de :

- clarifier quelles données sont utilisables, lesquelles doivent être exclues ;  
- définir un traitement robuste et reproductible des nouvelles colonnes ;  
- faire évoluer le schéma de la base via Alembic ;  
- enrichir la base de données et les possibilités de modélisation sans casser l’API ni les workflows existants.

Ce travail constitue une mise en situation complète d’intégration de nouvelles données dans un cadre d’IA responsable.
