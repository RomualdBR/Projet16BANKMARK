from collections import Counter
import csv
import io
import json
from pathlib import Path
import statistics
import zipfile

from bankmark.exceptions import FichierDonneesErreur, LigneInvalideErreur
from bankmark.structures import COLONNES_NUMERIQUES, Contact, tableau_croise
from bankmark.texte import decouper_ligne, est_entier, lire_codebook, numero_mois, trier_mois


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
                numero_mois(valeur)
            converties[colonne] = valeur

    return converties, inconnues_ligne


def charger_contacts(chemin, codebook, membre="bank-full.csv", journal=None):
    """Charge les contacts valides et retourne (contacts, rapport_qualite)."""
    contacts = []
    motifs = Counter()
    inconnus = Counter()
    nb_valides = 0
    nb_rejets = 0

    flux, archive = ouvrir_texte(chemin, membre=membre)
    try:
        # On ignore la première ligne (en-tête CSV)
        en_tete_lue = False
        numero_ligne = 0

        for ligne_brute in flux:
            numero_ligne = numero_ligne + 1
            ligne_propre = ligne_brute.strip()

            if ligne_propre == "":
                continue

            if not en_tete_lue:
                en_tete_lue = True
                continue

            valeurs = decouper_ligne(ligne_brute)

            try:
                valeurs_converties, inconnues_ligne = convertir_ligne(
                    valeurs,
                    numero_ligne,
                    codebook,
                )
            except LigneInvalideErreur as exc:
                nb_rejets = nb_rejets + 1
                motifs[exc.motif] = motifs[exc.motif] + 1
                if journal is not None:
                    journal.warning("Ligne %d rejetée : %s", exc.numero_ligne, exc.motif)
                continue

            for colonne in inconnues_ligne:
                inconnus[colonne] = inconnus[colonne] + 1

            souscrit = str(valeurs_converties.get("y", "")).lower() == "yes"
            nb_valides = nb_valides + 1
            identifiant = "C" + str(nb_valides)

            contact = Contact(
                identifiant=identifiant,
                valeurs=valeurs_converties,
                souscrit=souscrit,
            )
            contacts.append(contact)
    finally:
        flux.close()
        if archive is not None:
            archive.close()

    rapport_qualite = {
        "valides": nb_valides,
        "rejets": nb_rejets,
        "motifs": dict(motifs),
        "inconnus": dict(inconnus),
    }
    return contacts, rapport_qualite


def bilan(contacts, codebook, chemin_full=None, chemin_sample=None):
    """Construit un rapport synthétique JSON-ready sur les contacts chargés."""
    nb_contacts = len(contacts)
    nb_oui = 0
    soldes = []
    mois_bruts = []

    for contact in contacts:
        if contact.souscrit:
            nb_oui = nb_oui + 1
        solde = contact.valeurs.get("balance", 0)
        soldes.append(float(solde))
        mois_bruts.append(str(contact.valeurs.get("month", "")))

    nb_non = nb_contacts - nb_oui
    taux_global = (nb_oui / nb_contacts) if nb_contacts > 0 else 0.0

    # Top 3 professions par taux de souscription
    croise_job = tableau_croise(contacts, "job", codebook)
    liste_jobs = []
    for libelle, infos in croise_job.items():
        liste_jobs.append((libelle, infos["effectif"], infos["taux"]))
    liste_jobs.sort(key=lambda item: (-item[2], item[0]))

    top3_professions = []
    for libelle, effectif, taux in liste_jobs[:3]:
        top3_professions.append({
            "profession": libelle,
            "effectif": effectif,
            "taux": round(taux, 4),
        })

    # Taux de souscription par mois dans l'ordre calendaire
    croise_mois = tableau_croise(contacts, "month", codebook)
    mois_uniques = []
    for m in mois_bruts:
        if m and m not in mois_uniques:
            mois_uniques.append(m)
    mois_tries = trier_mois(mois_uniques)

    taux_par_mois = {}
    for mois_code in mois_tries:
        libelle_mois = mois_code
        if codebook is not None and "month" in codebook:
            _, modalites_mois = codebook["month"]
            if modalites_mois is not None and mois_code in modalites_mois:
                libelle_mois = modalites_mois[mois_code]
        infos_mois = croise_mois.get(libelle_mois, {"taux": 0.0})
        taux_par_mois[mois_code] = round(infos_mois["taux"], 4)

    # Solde : médiane et écart-type (population)
    if len(soldes) > 0:
        solde_median = float(statistics.median(soldes))
        if len(soldes) > 1:
            solde_ecart_type = float(statistics.pstdev(soldes))
        else:
            solde_ecart_type = 0.0
    else:
        solde_median = 0.0
        solde_ecart_type = 0.0

    # Tailles des fichiers sources si fournis
    tailles_fichiers = {}
    for etiquette, chemin in (("full", chemin_full), ("sample", chemin_sample)):
        if chemin is not None:
            p = Path(chemin)
            if p.exists():
                tailles_fichiers[etiquette] = p.stat().st_size

    return {
        "effectif_total": nb_contacts,
        "repartition": {"Oui": nb_oui, "Non": nb_non},
        "taux_souscription": round(taux_global, 4),
        "top3_professions": top3_professions,
        "taux_par_mois": taux_par_mois,
        "solde": {
            "mediane": round(solde_median, 2),
            "ecart_type": round(solde_ecart_type, 2),
        },
        "fichiers_octets": tailles_fichiers,
    }


def exporter_lisible(contacts, codebook, chemin_sortie):
    """Exporte les contacts vers un CSV lisible en français."""
    sortie = Path(chemin_sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)

    colonnes_cles = list(codebook.keys())
    noms_colonnes = ["identifiant"]
    for cle in colonnes_cles:
        libelle, _ = codebook[cle]
        noms_colonnes.append(libelle)
    noms_colonnes.append("souscrit")

    with sortie.open("w", encoding="utf-8", newline="") as flux:
        ecrivain = csv.DictWriter(flux, fieldnames=noms_colonnes, delimiter=";")
        ecrivain.writeheader()

        for contact in contacts:
            ligne_dict = {"identifiant": contact.identifiant}
            for cle in colonnes_cles:
                libelle, modalites = codebook[cle]
                valeur = contact.valeurs.get(cle, "")
                valeur_str = str(valeur)
                if modalites is not None and valeur_str in modalites:
                    ligne_dict[libelle] = modalites[valeur_str]
                else:
                    ligne_dict[libelle] = valeur_str
            ligne_dict["souscrit"] = "Oui" if contact.souscrit else "Non"
            ecrivain.writerow(ligne_dict)

    return sortie


def exporter_json(rapport, chemin_sortie):
    """Exporte le rapport d'analyse au format JSON UTF-8 indenté."""
    sortie = Path(chemin_sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)

    with sortie.open("w", encoding="utf-8") as flux:
        json.dump(rapport, flux, ensure_ascii=False, indent=2)

    return sortie