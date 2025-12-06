# 📘 Brief 2 – Module 3  
## Installation & étapes techniques (FastIA – nouvelles données + Alembic)

Ce README explique **pas à pas** comment :

1. Installer l’environnement
2. Mettre à jour les modèles SQLAlchemy
3. Générer et appliquer la migration Alembic
4. Nettoyer les nouvelles données CSV
5. Insérer les données dans la base (`records` + `record_extra`)
6. Vérifier que l’API fonctionne toujours

---

## 0. Prérequis

- Python >= 3.10
- Un environnement virtuel déjà créé (par ex. `.venv`)
- Un projet existant Module 3 – Brief 1 avec :
  - `app/` (FastAPI + modèles)
  - `ml/` (scripts ML)
  - `alembic/` (déjà initialisé)
  - `fast.db` (base SQLite existante)

---

## 1. Activer l’environnement virtuel

### Sous Windows (PowerShell)

```powershell
cd "C:\Users\benmo\source\repos\M3 BREIF 1 BD"
.\.venv\Scripts\Activate.ps1
```

Vérifier :

```bash
python --version
```

---

## 2. Installer les dépendances Python

Si ce n’est pas déjà fait :

```bash
pip install pandas sqlalchemy alembic fastapi uvicorn scikit-learn mlflow python-dotenv
```

---

## 3. Mettre en place le nouveau fichier CSV

Créer un dossier `data/` à la racine du projet (si pas déjà présent) :

```text
M3 BREIF 1 BD/
└── data/
    └── data-all-complete.csv
```

Renommer ton fichier fourni en `data-all-complete.csv` pour simplifier.

---

## 4. Mise à jour des modèles SQLAlchemy

### Fichier : `app/models.py`

Voici une version de référence simplifiée intégrant `Record` et `RecordExtra` :

> 💡 À adapter si tu as déjà des champs supplémentaires.

```python
from sqlalchemy import Column, Integer, Float, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base  # Base vient de app.db (Module 3 Brief 1)

class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)

    age = Column(Integer)
    niveau_etude = Column(Integer)  # encodé en ordinal
    revenu_estime_mois = Column(Float)
    historique_credits = Column(Float)
    score_credit = Column(Float)
    loyer_mensuel = Column(Float)
    montant_pret = Column(Float)
    anciennete_compte_jours = Column(Integer)

    historique_credits_missing = Column(Boolean, default=False)
    score_credit_missing = Column(Boolean, default=False)

    risque_personnel = Column(Float)

    # Relation 1–1 vers les données supplémentaires
    extra = relationship(
        "RecordExtra",
        back_populates="record",
        uselist=False,
        cascade="all, delete-orphan",
    )

class RecordExtra(Base):
    __tablename__ = "record_extra"

    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey("records.id"), unique=True, index=True)

    nb_enfants = Column(Integer)
    quotient_caf = Column(Float)

    record = relationship("Record", back_populates="extra")
```

---

## 5. Migration Alembic – création de la table `record_extra`

### 5.1. Vérifier `alembic/env.py`

Assure-toi d’avoir dans `alembic/env.py` :

```python
from app.db import Base
from app import models  # important pour que Alembic voie les tables

target_metadata = Base.metadata
```

### 5.2. Générer la migration automatiquement

Dans le terminal (toujours avec l’environnement activé) :

```bash
alembic revision --autogenerate -m "add record_extra table"
```

Un fichier est créé dans `alembic/versions/`.  
Tu dois y voir une fonction `upgrade()` avec un `op.create_table("record_extra", ...)`.

### 5.3. Appliquer la migration

```bash
alembic upgrade head
```

➡ Crée physiquement la table `record_extra` dans `fast.db`.  
➡ Ne touche pas à la table `records`.

---

## 6. Pipeline de nettoyage et de séparation des données

### Fichier : `ml/preprocessing.py`

Ce module fournit une fonction :

```python
def preprocess_raw_to_ethique_and_extra(csv_path: str):
    """Lit le CSV brut et renvoie deux DataFrame :
    - df_records : colonnes pour la table records
    - df_extra   : colonnes pour la table record_extra
    """
```

Une implémentation d’exemple est fournie dans `ml_preprocessing.py` (fichier joint).

---

## 7. Script d’import des données en base

### Fichier : `ml/import_data.py`

Ce script :

1. Lit le CSV brut
2. Passe par `preprocess_raw_to_ethique_and_extra`
3. Insère dans `records`
4. Insère les colonnes supplémentaires dans `record_extra`

Commande :

```bash
python -m ml.import_data
```

Après exécution :

- `records` contient les anciennes + nouvelles lignes (colonnes noyau)
- `record_extra` contient les données supplémentaires liées via `record_id`

Une implémentation d’exemple est fournie dans `ml_import_data.py` (fichier joint).

---

## 8. Vérification via l’API FastAPI

Lancer l’API :

```bash
uvicorn app.main:app --reload
```

Puis ouvrir Swagger :

👉 http://127.0.0.1:8000/docs

- Tester `GET /records/`
- Les données doivent apparaître normalement
- La structure de réponse n’a pas changé (pas de rupture de compatibilité)

---

## 9. (Optionnel) Route pour consulter les extras

Tu peux ajouter une route FastAPI, par exemple :

```python
@router.get("/records/{record_id}/extra")
def read_record_extra(record_id: int, db: Session = Depends(get_db)):
    extra = db.query(models.RecordExtra).filter(models.RecordExtra.record_id == record_id).first()
    if not extra:
        raise HTTPException(status_code=404, detail="Extras not found")
    return extra
```

---

## 10. Résumé des commandes à lancer dans l’ordre

1️⃣ Activer l’environnement virtuel  
2️⃣ Vérifier / adapter `app/models.py`  
3️⃣ Vérifier `alembic/env.py`  
4️⃣ Générer migration :

```bash
alembic revision --autogenerate -m "add record_extra table"
```

5️⃣ Appliquer migration :

```bash
alembic upgrade head
```

6️⃣ Importer les données :

```bash
python -m ml.import_data
```

7️⃣ Lancer l’API :

```bash
uvicorn app.main:app --reload
```

---


