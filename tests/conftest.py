# tests/conftest.py
"""Fixtures pytest réutilisables pour BankMark."""

from pathlib import Path
import io
import zipfile
import pytest

CODEBOOK_TEXTE = """# Codebook de test
age | Âge (années) | numérique
job | Profession | admin.:Employé administratif ; management:Cadre ; unknown:Inconnu
marital | Situation familiale | married:Marié ; single:Célibataire
education | Niveau d'études | secondary:Secondaire ; tertiary:Supérieur
default | Crédit en défaut | no:Non ; yes:Oui
balance | Solde annuel moyen (euros) | numérique
housing | Prêt immobilier | no:Non ; yes:Oui
loan | Prêt personnel | no:Non ; yes:Oui
contact | Canal du dernier contact | cellular:Portable ; telephone:Fixe
day | Jour du dernier contact | numérique
month | Mois du dernier contact | jan:janvier ; may:mai ; oct:octobre
duration | Durée du dernier appel (s) | numérique
campaign | Contacts pendant la campagne | numérique
pdays | Jours depuis la campagne précédente | numérique
previous | Contacts avant la campagne | numérique
poutcome | Résultat de la campagne précédente | unknown:Inconnu ; success:Succès
y | Souscription d'un dépôt à terme | no:Non ; yes:Oui
"""

ENTETE_CSV = (
    "age;job;marital;education;default;balance;housing;loan;"
    "contact;day;month;duration;campaign;pdays;previous;poutcome;y"
)

LIGNES_CSV = [
    "35;management;married;tertiary;no;1500;yes;no;cellular;15;may;240;1;-1;0;unknown;yes",
    "42;admin.;single;secondary;no;-200;no;no;telephone;5;oct;120;2;30;1;success;no",
    "29;unknown;single;tertiary;no;400;yes;yes;cellular;20;jan;180;1;-1;0;unknown;no",
]


@pytest.fixture
def fichier_codebook(tmp_path):
    """Crée un codebook.txt temporaire."""
    chemin = tmp_path / "codebook.txt"
    chemin.write_text(CODEBOOK_TEXTE, encoding="utf-8")
    return chemin


@pytest.fixture
def fichier_csv(tmp_path):
    """Crée un CSV valide temporaire."""
    contenu = "\n".join([ENTETE_CSV] + LIGNES_CSV) + "\n"
    chemin = tmp_path / "bank-full.csv"
    chemin.write_text(contenu, encoding="utf-8")
    return chemin


@pytest.fixture
def zip_imbrique(tmp_path, fichier_csv):
    """Crée archive_externe.zip contenant sous_archive.zip -> bank-full.csv."""
    tampon_interne = io.BytesIO()
    with zipfile.ZipFile(tampon_interne, "w", compression=zipfile.ZIP_DEFLATED) as zf_inner:
        zf_inner.write(fichier_csv, arcname="bank-full.csv")

    chemin_zip = tmp_path / "archive_externe.zip"
    with zipfile.ZipFile(chemin_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf_outer:
        zf_outer.writestr("sous_archive.zip", tampon_interne.getvalue())

    return chemin_zip