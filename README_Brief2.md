
# 📘 Brief 2 – Module 3  
## 📦 Intégration de nouvelles données & Migration Alembic  
### Projet FastIA – Mise à jour de la base & ingestion de données

---

# 🧩 1. Contexte du Brief

L’entreprise FastIA poursuit l’industrialisation de son pipeline de données.  
Après avoir :

- nettoyé les données (Module 2),
- exposé la base via une API FastAPI (Module 3 – Brief 1),

FastIA souhaite maintenant **intégrer une nouvelle source CSV** contenant des colonnes supplémentaires afin d’améliorer les modèles d’IA.

Ces données doivent être :

1. **analysées**,  
2. **nettoyées**,  
3. **intégrées au schéma relationnel existant**,  
4. **migrées proprement via Alembic**,  
5. **insérées sans casser l’API existante**.

**Et tout cela avec Alembic pour versionner les changements.**

---

# 🧪 2. Analyse des nouvelles données

Le nouveau fichier contient des colonnes supplémentaires :

- `nb_enfants`
- `quotient_caf`
- + autres colonnes sensibles (ex : orientation sexuelle)

### Conclusions d’analyse

- Certaines colonnes doivent être **exclues** (orientation, données sensibles).
- Certaines colonnes doivent être **nettoyées** (types incohérents, NaN).
- Certaines colonnes ne peuvent pas être ajoutées dans `records` (sinon : rupture API & modèle IA).
- Il faut donc une **table d’extension**.

---

# 🏗️ 3. Évolution du schéma de la base via Alembic

## Pourquoi Alembic ?
- Versionner le schéma.
- Assurer une migration reproductible.
- Ne pas casser la base existante.
- Respecter les contraintes du brief et des pratiques professionnelles.

## Décision : créer une nouvelle table `record_extra`
Elle contient toutes les colonnes supplémentaires (Brief 2).

### 🎯 Nouvelle table créée :

```
record_extra (
    id              INTEGER PRIMARY KEY,
    record_id       INTEGER FOREIGN KEY → records.id,
    nb_enfants      INTEGER,
    quotient_caf    FLOAT
)
```

### Migration générée

Fichier Alembic ajouté dans :  
`alembic/versions/20251202_add_record_extra_table.py`

Appliqué avec :

```
alembic upgrade head
```

---

# 🧹 4. Nettoyage & préparation des données

Réalisé dans :

📄 `ml/preprocessing.py`

### Pipeline mis à jour
- Nettoyage des anciennes colonnes (comme Brief 1).
- Nettoyage des **nouvelles colonnes**.
- Suppression des colonnes sensibles.
- Conversion des types.
- Séparation en deux DataFrames :

```
df_main  → pour la table records
df_extra → pour record_extra
```

---

# 🔄 5. Insertion en base des nouvelles données

Réalisée avec :

📄 `ml/import_data.py`

### Processus d’insertion :

1️⃣ Insérer une ligne dans `records` (colonnes déjà existantes).  
2️⃣ Récupérer l’ID généré (`rec.id`).  
3️⃣ Insérer la ligne correspondante dans `record_extra`.

⚠️ L’API existante n’est **jamais modifiée**.

---

# 🌐 6. API – Compatibilité assurée

- Aucune route modifiée.
- L’API `GET /records/` fonctionne toujours.
- Une route optionnelle peut être ajoutée pour voir les extras :

```
GET /records/{id}/extra
```

Non obligatoire dans le brief.

---

# 📦 7. Livrables fournis

### ✔ Rapport d’analyse des fichiers reçus  
Analyse qualitative des colonnes, types, valeurs manquantes et sensibilité.

### ✔ Script de migration Alembic  
`20251202_add_record_extra_table.py`

### ✔ Base de données mise à jour  
`fast.db` mis à jour via migration.

### ✔ Pipeline de nettoyage mis à jour  
`ml/preprocessing.py`  
`ml/import_data.py`

### ✔ README explicatif (ce fichier)

---

# 🧠 8. Décisions éthiques

- Exclusion de colonnes sensibles (orientation sexuelle, etc.)
- Pas de modification de la table existante pour éviter effets secondaires.
- Construction d’une table séparée garantissant la confidentialité et modularité.
- Préservation des données historiques.

---

# 🎯 9. Résumé final

Le Brief 2 consistait à **étendre proprement la base du Brief 1**, en intégrant de nouvelles colonnes tout en :

- respectant l’API existante,
- versionnant les modifications avec Alembic,
- nettoyant les données avec un pipeline reproductible,
- stockant proprement les nouveaux attributs dans une table dédiée.

➡️ **La base est maintenant cohérente, propre, extensible et prête pour les futurs modèles IA.**

---

# 📁 10. Structure du projet

```
M3/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── routes/
│   └── schemas.py
│
├── ml/
│   ├── preprocessing.py
│   ├── import_data.py
│   └── train_model.py
│
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 20251202_add_record_extra_table.py
│
├── data/
│   ├── original.csv
│   └── cleaned.csv
│
└── fast.db
```

---

# 🏁 Fin du README


