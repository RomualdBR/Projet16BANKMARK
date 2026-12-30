from collections import Counter
import csv
import io
import json
from pathlib import Path
import statistics
import zipfile

from bankmark.exceptions import FichierDonneesErreur, LigneInvalideErreur
from bankmark.structures import COLONNES_NUMERIQUES, Contact
from bankmark.texte import est_entier, lire_codebook, numero_mois


def charger_codebook(chemin):
    """Charge codebook.txt et lève FichierDonneesErreur en cas de problème."""
    chemin_fichier = Path(chemin)

    try:
        # utf-8-sig gère aussi un éventuel BOM UTF-8
        with chemin_fichier.open("r", encoding="utf-8-sig") as flux:
            lignes = flux.readlines()
        return lire_codebook(lignes)
    except (OSError, ValueError) as exc:
        raise FichierDonneesErreur(
            f"Impossible de charger le codebook '{chemin_fichier}' : {exc}"
        ) from exc


def _extraire_membre_zip(archive, membre, profondeur=0):
    """Recherche un membre dans une archive ZIP, y compris dans des ZIP imbriqués."""
    if profondeur > 3:
        return None

    # 1. Recherche directe dans l'archive courante
    for nom in archive.namelist():
        if nom == membre or nom.endswith("/" + membre):
            return archive.read(nom)

    # 2. Recherche récursive dans les sous-archives .zip imbriquées
    for nom in archive.namelist():
        if nom.lower().endswith(".zip"):
            sous_octets = archive.read(nom)
            try:
                with zipfile.ZipFile(io.BytesIO(sous_octets)) as sous_archive:
                    trouve = _extraire_membre_zip(
                        sous_archive,
                        membre,
                        profondeur=profondeur + 1,
                    )
                    if trouve is not None:
                        return trouve
            except zipfile.BadZipFile:
                continue

    return None


def ouvrir_texte(chemin, membre="bank-full.csv"):
    """Ouvre un .csv ou un .zip (simple ou imbriqué) et renvoie (flux_texte, archive_ou_none)."""
    chemin_fichier = Path(chemin)

    if not chemin_fichier.exists():
        raise FichierDonneesErreur(f"Fichier introuvable: {chemin_fichier}")

    # Cas 1 : fichier CSV direct
    if chemin_fichier.suffix.lower() != ".zip":
        try:
            flux = chemin_fichier.open("r", encoding="utf-8-sig", newline="")
            return flux, None
        except OSError as exc:
            raise FichierDonneesErreur(
                f"Impossible d'ouvrir '{chemin_fichier}' : {exc}"
            ) from exc

    # Cas 2 : archive ZIP (avec éventuel ZIP imbriqué)
    try:
        archive = zipfile.ZipFile(chemin_fichier, "r")
    except (OSError, zipfile.BadZipFile) as exc:
        raise FichierDonneesErreur(
            f"Archive ZIP invalide '{chemin_fichier}' : {exc}"
        ) from exc

    try:
        octets = _extraire_membre_zip(archive, membre)
        if octets is None:
            raise FichierDonneesErreur(
                f"Membre '{membre}' introuvable dans '{chemin_fichier}'"
            )

        # Décodage texte en mémoire (UTF-8 avec fallback latin-1 pour les archives UCI)
        try:
            texte = octets.decode("utf-8-sig")
        except UnicodeDecodeError:
            texte = octets.decode("latin-1")

        tampon = io.StringIO(texte, newline="")
        flux_texte = io.TextIOWrapper(
            io.BytesIO(tampon.getvalue().encode("utf-8")),
            encoding="utf-8",
            newline="",
        )
        return flux_texte, archive
    except Exception:
        archive.close()
        raise


def convertir_ligne(valeurs, numero, codebook):
    """Valide et convertit une ligne CSV en dictionnaire typé (ou lève LigneInvalideErreur)."""
    colonnes_attendues = list(codebook.keys())
    nb_attendu = len(colonnes_attendues)

    if len(valeurs) != nb_attendu:
        raise LigneInvalideErreur(
            numero,
            f"nombre de colonnes incorrect ({len(valeurs)} au lieu de {nb_attendu})",
        )

    converties = {}
    inconnues_ligne = []

    for colonne, valeur_brute in zip(colonnes_attendues, valeurs):
        valeur = valeur_brute.strip()
        libelle, modalites = codebook[colonne]

        # Vérifie les valeurs manquantes (chaîne vide)
        if valeur == "":
            raise LigneInvalideErreur(
                numero,
                f"valeur manquante (colonne {colonne})",
            )

        # Les 'unknown' sont conservés et comptabilisés comme manquants (pas des rejets)
        if valeur.lower() == "unknown":
            inconnues_ligne.append(colonne)
            converties[colonne] = "unknown"
            continue

        # Variable numérique (détectée par le codebook ou la liste de référence)
        est_num = modalites is None or colonne in COLONNES_NUMERIQUES
        if est_num:
            if not est_entier(valeur):
                raise LigneInvalideErreur(
                    numero,
                    f"valeur non numérique (colonne {colonne}: '{valeur}')",
                )
            converties[colonne] = int(valeur)
        else:
            # Variable qualitative : doit appartenir au dictionnaire du codebook
            if valeur not in modalites:
                raise LigneInvalideErreur(
                    numero,
                    f"code hors dictionnaire (colonne {colonne}: '{valeur}')",
                )
            if colonne == "month":
                # Vérifie que le mois est valide via numero_mois
                numero_mois(valeur)
            converties[colonne] = valeur

    return converties, inconnues_ligne

def charger_contacts(chemin, codebook, membre="bank-full.csv", journal=None):
    return [], {"valides": 0, "rejets": 0, "motifs": Counter(), "inconnus": Counter()}


def bilan(contacts, codebook, chemin_full=None, chemin_sample=None):
    return {}


def exporter_lisible(contacts, codebook, chemin_sortie):
    return Path(chemin_sortie)


def exporter_json(rapport, chemin_sortie):
    return Path(chemin_sortie)