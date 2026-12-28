# Tuple ordonné des abréviations anglaises des mois (index + 1 = numéro du mois)
MOIS = (
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec",
)


def analyser_modalites(texte):
    """Transforme 'no:Non; yes:Oui' en {'no': 'Non', 'yes': 'Oui'}."""
    modalites = {}
    # Découpe la chaîne sur ';' pour isoler chaque paire clé:valeur
    morceaux = texte.split(";")
    for morceau in morceaux:
        morceau = morceau.strip()
        # Ignore les morceaux vides (ex: point-virgule final)
        if not morceau:
            continue

        # Sépare sur le premier ':' uniquement
        gauche, separateur, droite = morceau.partition(":")
        if not separateur:
            raise ValueError(f"Format de modalité invalide : {morceau}")

        # Nettoie les espaces et éventuels guillemets autour de la clé et du libellé
        cle = gauche.strip().strip('"')
        valeur = droite.strip().strip('"')
        modalites[cle] = valeur

    return modalites


def analyser_ligne_codebook(ligne):
    """Renvoie (colonne, libellé, modalités) ; modalités vaut None si numérique."""
    # Découpe la ligne sur '|' : colonne | libellé | description
    parties = [p.strip() for p in ligne.split("|")]
    if len(parties) < 2:
        raise ValueError(f"Ligne de codebook invalide : {ligne}")

    colonne = parties[0]
    libelle = parties[1]
    description = parties[2] if len(parties) >= 3 else ""

    if not colonne or not libelle:
        raise ValueError(f"Colonne ou libellé manquant : {ligne}")

    # Si la description est vide ou vaut "numérique" (avec/sans accent, peu importe la casse),
    # il n'y a pas de dictionnaire de modalités à construire.
    if description == "" or description.lower() in {"numérique", "numerique"}:
        modalites = None
    else:
        modalites = analyser_modalites(description)

    return (colonne, libelle, modalites)


def lire_codebook(lignes):
    """Construit {colonne: (libellé, modalités)} en ignorant lignes vides et commentaires."""
    codebook = {}
    for ligne in lignes:
        nettoyee = ligne.strip()
        # Ignore les lignes vides et les commentaires commençant par '#'
        if not nettoyee or nettoyee.startswith("#"):
            continue
        colonne, libelle, modalites = analyser_ligne_codebook(nettoyee)
        codebook[colonne] = (libelle, modalites)
    return codebook


def decouper_ligne(ligne):
    """Découpe une ligne CSV sur ';' et retire les guillemets entourant chaque champ."""
    # Retire les retours à la ligne Windows/Linux avant de découper
    nettoyee = ligne.rstrip("\r\n")
    return [champ.strip().strip('"') for champ in nettoyee.split(";")]


# --- Fonctions des prochaines branches (stubs en attente) ---

def est_entier(texte):
    return 0


def numero_mois(abrev):
    return 0


def trier_mois(abrevs):
    return 0


def fiche_contact(codebook, entete, valeurs):
    return 0


def histogramme_texte(effectifs, largeur):
    return 0