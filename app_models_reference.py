from sqlalchemy import Column, Integer, Float, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base  # Base vient de app.db

class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)

    age = Column(Integer)
    niveau_etude = Column(Integer)
    revenu_estime_mois = Column(Float)
    historique_credits = Column(Float)
    score_credit = Column(Float)
    loyer_mensuel = Column(Float)
    montant_pret = Column(Float)
    anciennete_compte_jours = Column(Integer)

    historique_credits_missing = Column(Boolean, default=False)
    score_credit_missing = Column(Boolean, default=False)

    risque_personnel = Column(Float)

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
