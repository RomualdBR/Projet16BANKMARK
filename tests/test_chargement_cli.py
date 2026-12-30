# tests/test_chargement_cli.py
"""Tests du chargement ZIP imbriqué, de la validation stricte et de la CLI."""

import json
import pytest

from bankmark import cli
from bankmark.chargement import charger_codebook, charger_contacts
from bankmark.exceptions import FichierDonneesErreur


def test_chargement_zip_imbrique(fichier_codebook, zip_imbrique):
    codebook = charger_codebook(fichier_codebook)
    contacts, qualite = charger_contacts(
        zip_imbrique,
        codebook,
        membre="bank-full.csv",
    )
    assert len(contacts) == 3
    assert qualite["rejets"] == 0


def test_rejet_lignes_invalides(tmp_path, fichier_codebook):
    codebook = charger_codebook(fichier_codebook)
    contenu = (
        "age;job;marital;education;default;balance;housing;loan;"
        "contact;day;month;duration;campaign;pdays;previous;poutcome;y\n"
        "35;management;married;tertiary;no;1500;yes;no;cellular;15;may;240;1;-1;0;unknown;yes\n"
        "ligne_tronquee;management\n"
        "abc;management;married;tertiary;no;1500;yes;no;cellular;15;may;240;1;-1;0;unknown;yes\n"
    )
    chemin = tmp_path / "sale.csv"
    chemin.write_text(contenu, encoding="utf-8")

    contacts, qualite = charger_contacts(chemin, codebook, membre="sale.csv")
    assert len(contacts) == 1
    assert qualite["valides"] == 1
    assert qualite["rejets"] == 2


def test_fichier_absent_erreur_cli(tmp_path, fichier_codebook):
    sortie_json = tmp_path / "rapport.json"
    sortie_csv = tmp_path / "contacts.csv"
    log_path = tmp_path / "rejets.log"

    code_retour = cli.main([
        "--source", str(tmp_path / "inexistant.csv"),
        "--codebook", str(fichier_codebook),
        "--sortie-json", str(sortie_json),
        "--sortie-csv", str(sortie_csv),
        "--log", str(log_path),
    ])
    assert code_retour == 1


def test_cli_bout_en_bout(tmp_path, fichier_codebook, zip_imbrique):
    sortie_json = tmp_path / "rapport.json"
    sortie_csv = tmp_path / "contacts.csv"
    log_path = tmp_path / "rejets.log"

    code_retour = cli.main([
        "--source", str(zip_imbrique),
        "--membre", "bank-full.csv",
        "--codebook", str(fichier_codebook),
        "--moteur", "numpy",
        "--sortie-json", str(sortie_json),
        "--sortie-csv", str(sortie_csv),
        "--log", str(log_path),
    ])
    assert code_retour == 0
    assert sortie_json.exists()
    assert sortie_csv.exists()

    rapport = json.loads(sortie_json.read_text(encoding="utf-8"))
    assert rapport["effectif_total"] == 3
    assert rapport["qualite"]["valides"] == 3