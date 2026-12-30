# bankmark/cli.py
"""Phase 4 : interface en ligne de commande (argparse) pour BankMark."""

import argparse
import logging
from pathlib import Path
import sys

from bankmark.analyse import MOTEURS, chronometrer, facteurs_principaux, synthese
from bankmark.chargement import (
    bilan,
    charger_codebook,
    charger_contacts,
    exporter_json,
    exporter_lisible,
)
from bankmark.exceptions import BankMarkErreur
from bankmark.structures import COLONNES_NUMERIQUES, vers_matrice


def construire_parseur():
    """Construit le parseur d'arguments de la ligne de commande."""
    parseur = argparse.ArgumentParser(
        prog="bankmark",
        description="Analyse du jeu UCI Bank Marketing sans Pandas (NumPy uniquement).",
    )
    parseur.add_argument(
        "--source",
        default="donnees/bank-additional.zip",
        help="Chemin vers le fichier .csv ou l'archive .zip source.",
    )
    parseur.add_argument(
        "--membre",
        default="bank-full.csv",
        help="Nom du fichier CSV à extraire dans l'archive ZIP.",
    )
    parseur.add_argument(
        "--codebook",
        default="donnees/codebook.txt",
        help="Chemin vers le fichier codebook.txt.",
    )
    parseur.add_argument(
        "--moteur",
        choices=("numpy", "boucles"),
        default="numpy",
        help="Moteur de calcul statistique à utiliser.",
    )
    parseur.add_argument(
        "--sortie-json",
        default="sorties/rapport.json",
        help="Chemin du rapport JSON de sortie.",
    )
    parseur.add_argument(
        "--sortie-csv",
        default="sorties/contacts_lisibles.csv",
        help="Chemin du CSV lisible en français.",
    )
    parseur.add_argument(
        "--chronometrer",
        action="store_true",
        help="Compare le temps d'exécution des deux moteurs sur ~135k lignes.",
    )
    parseur.add_argument(
        "--log",
        default="sorties/rejets.log",
        help="Chemin du journal des lignes rejetées.",
    )
    return parseur


def configurer_journal(chemin_log):
    """Configure un logger simple vers fichier (et console pour les warnings)."""
    chemin = Path(chemin_log)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    journal = logging.getLogger("bankmark")
    journal.setLevel(logging.INFO)
    journal.handlers.clear()

    gestionnaire_fichier = logging.FileHandler(chemin, mode="w", encoding="utf-8")
    format_log = logging.Formatter("%(levelname)s | %(message)s")
    gestionnaire_fichier.setFormatter(format_log)
    journal.addHandler(gestionnaire_fichier)

    return journal


def main(argv=None):
    """Point d'entrée principal de BankMark."""
    parseur = construire_parseur()
    args = parseur.parse_args(argv)

    journal = configurer_journal(args.log)

    try:
        # 1. Chargement du codebook et des contacts (avec contrôle qualité)
        codebook = charger_codebook(args.codebook)
        contacts, qualite = charger_contacts(
            args.source,
            codebook,
            membre=args.membre,
            journal=journal,
        )

        # 2. Conversion vers matrices NumPy X (N, 7) et y (N,)
        X, y = vers_matrice(contacts)

        # 3. Synthèse statistique avec le moteur choisi
        moteur = MOTEURS[args.moteur]
        resume_moteur = synthese(moteur, X, y)

        # 4. Classement des facteurs explicatifs
        libelles_num = {}
        for colonne in COLONNES_NUMERIQUES:
            if colonne in codebook:
                libelles_num[colonne] = codebook[colonne][0]
            else:
                libelles_num[colonne] = colonne
        top_facteurs = facteurs_principaux(X, y, libelles_num, k=7)

        # 5. Bilan global et exports JSON / CSV
        rapport = bilan(contacts, codebook, chemin_full=args.source)
        rapport["qualite"] = qualite
        rapport["moteur_utilise"] = args.moteur
        rapport["synthese_moteur"] = resume_moteur
        rapport["facteurs_principaux"] = [
            {"colonne": col, "libelle": lib, "correlation": round(corr, 4)}
            for col, lib, corr in top_facteurs
        ]

        if args.chronometrer and X.shape[0] > 0:
            chrono = chronometrer(X, y)
            rapport["chronometrage"] = chrono
            print(
                f"Chrono ({chrono['lignes']} lignes) : "
                f"boucles={chrono['boucles_s']:.4f}s, "
                f"numpy={chrono['numpy_s']:.4f}s, "
                f"accel={chrono['acceleration']:.1f}x"
            )

        exporter_json(rapport, args.sortie_json)
        exporter_lisible(contacts, codebook, args.sortie_csv)

        print(
            f"Terminé : {qualite['valides']} valides, "
            f"{qualite['rejets']} rejets -> {args.sortie_json}"
        )
        return 0

    except BankMarkErreur as exc:
        journal.error("%s", exc)
        print(f"Erreur BankMark : {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())