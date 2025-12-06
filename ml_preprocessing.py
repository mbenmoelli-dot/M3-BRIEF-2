import pandas as pd
from datetime import datetime

def _encode_niveau_etude(series: pd.Series) -> pd.Series:
    """Encode un niveau d'étude textuel en ordinal simple."""
    mapping = {
        "aucun": 0,
        "brevet": 1,
        "bac": 2,
        "bac+2": 3,
        "licence": 3,
        "master": 4,
        "bac+5": 4,
        "doctorat": 5,
    }
    return series.str.lower().map(mapping).fillna(0).astype(int)


def preprocess_raw_to_ethique_and_extra(csv_path: str):
    """Lit le CSV brut et renvoie deux DataFrame :
    - df_records : pour la table records
    - df_extra   : pour la table record_extra
    """
    df = pd.read_csv(csv_path)

    # Corriger l'encodage de la nationalité si besoin
    df = df.rename(columns={
        "nationalitÃ©_francaise": "nationalite_francaise"
    })

    # Colonnes sensibles à supprimer
    cols_sensitive = [
        "nom",
        "prenom",
        "sexe",
        "nationalite_francaise",
        "orientation_sexuelle",
    ]
    for c in cols_sensitive:
        if c in df.columns:
            df = df.drop(columns=c)

    # Transformer la date en ancienneté (en jours)
    if "date_creation_compte" in df.columns:
        df["date_creation_compte"] = pd.to_datetime(
            df["date_creation_compte"], errors="coerce"
        )
        today = pd.Timestamp(datetime.today().date())
        df["anciennete_compte_jours"] = (today - df["date_creation_compte"]).dt.days
        df = df.drop(columns=["date_creation_compte"])

    # Encodage ordinal niveau_etude
    if "niveau_etude" in df.columns and df["niveau_etude"].dtype == object:
        df["niveau_etude"] = _encode_niveau_etude(df["niveau_etude"])

    # Colonnes numériques à convertir
    num_cols = [
        "age",
        "revenu_estime_mois",
        "historique_credits",
        "score_credit",
        "loyer_mensuel",
        "montant_pret",
        "anciennete_compte_jours",
        "nb_enfants",
        "quotient_caf",
    ]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    # Création des indicateurs de valeurs manquantes
    for col in ["historique_credits", "score_credit"]:
        if col in df.columns:
            missing_col = col + "_missing"
            df[missing_col] = df[col].isna().astype(int)

    # Imputation par médiane sur les colonnes numériques
    for c in num_cols:
        if c in df.columns:
            median_value = df[c].median()
            df[c] = df[c].fillna(median_value)

    # Construction du DataFrame pour records (noyau)
    cols_records = [
        "age",
        "niveau_etude",
        "revenu_estime_mois",
        "historique_credits",
        "score_credit",
        "loyer_mensuel",
        "montant_pret",
        "anciennete_compte_jours",
        "historique_credits_missing",
        "score_credit_missing",
        "risque_personnel",
    ]
    cols_records = [c for c in cols_records if c in df.columns]
    df_records = df[cols_records].copy()

    # Construction du DataFrame pour record_extra (nouveaux attributs)
    cols_extra = []
    if "nb_enfants" in df.columns:
        cols_extra.append("nb_enfants")
    if "quotient_caf" in df.columns:
        cols_extra.append("quotient_caf")

    df_extra = pd.DataFrame()
    if cols_extra:
        df_extra = df[cols_extra].copy()

    return df_records, df_extra


def preprocess_raw_to_ethique_df(csv_path: str):
    """Version compat : ne renvoie que le DataFrame records."""
    df_records, _ = preprocess_raw_to_ethique_and_extra(csv_path)
    return df_records
