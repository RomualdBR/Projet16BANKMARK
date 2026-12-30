# Liste ordonnée des mois en anglais (position 0 = jan, position 11 = dec)
MOIS = (
    "jan",
    "feb",
    "mar",
    "apr",
    "may",
    "jun",
    "jul",
    "aug",
    "sep",
    "oct",
    "nov",
    "dec",
)


def analyser_modalites(texte):
    """Transforme 'no:Non; yes:Oui' en dictionnaire {'no': 'Non', 'yes': 'Oui'}."""
    modalites = {}

    # On coupe la chaîne à chaque point-virgule
    morceaux = texte.split(";")

    for morceau in morceaux:
        # On enlève les espaces au début et à la fin
        morceau_propre = morceau.strip()

        # Si le morceau est vide (par exemple après le dernier ';'), on passe au suivant
        if morceau_propre == "":
            continue

        # On coupe en 3 parties autour du premier ':'
        gauche, separateur, droite = morceau_propre.partition(":")

        # Si ':' n'a pas été trouvé, le séparateur est vide -> erreur
        if separateur == "":
            raise ValueError("Format de modalité invalide : " + morceau_propre)

        # On nettoie la clé et la valeur (espaces puis guillemets)
        cle = gauche.strip()
        cle = cle.strip('"')

        valeur = droite.strip()
        valeur = valeur.strip('"')

        # On enregistre la traduction dans le dictionnaire
        modalites[cle] = valeur

    return modalites


def analyser_ligne_codebook(ligne):
    """Renvoie (colonne, libellé, modalités) ; modalités vaut None si numérique."""
    # On découpe la ligne sur '|'
    morceaux_bruts = ligne.split("|")

    # On nettoie chaque morceau dans une liste simple
    parties = []
    for morceau in morceaux_bruts:
        parties.append(morceau.strip())

    # Il faut au moins le nom de colonne et le libellé
    if len(parties) < 2:
        raise ValueError("Ligne de codebook invalide : " + ligne)

    colonne = parties[0]
    libelle = parties[1]

    # La 3e colonne est facultative
    if len(parties) >= 3:
        description = parties[2]
    else:
        description = ""

    if colonne == "" or libelle == "":
        raise ValueError("Colonne ou libellé manquant : " + ligne)

    # On met tout en minuscules pour comparer facilement
    description_minuscule = description.lower()

    # Si c'est numérique (ou vide), il n'y a pas de dictionnaire de modalités
    if description == "":
        modalites = None
    elif description_minuscule == "numérique":
        modalites = None
    elif description_minuscule == "numerique":
        modalites = None
    else:
        modalites = analyser_modalites(description)

    return (colonne, libelle, modalites)


def lire_codebook(lignes):
    """Construit {colonne: (libellé, modalités)} en ignorant vides et commentaires."""
    codebook = {}

    for ligne in lignes:
        ligne_propre = ligne.strip()

        # On ignore les lignes vides
        if ligne_propre == "":
            continue

        # On ignore les lignes de commentaire
        if ligne_propre.startswith("#"):
            continue

        colonne, libelle, modalites = analyser_ligne_codebook(ligne_propre)
        codebook[colonne] = (libelle, modalites)

    return codebook


def decouper_ligne(ligne):
    """Découpe une ligne CSV sur ';' et retire les guillemets de chaque champ."""
    # On enlève les retours à la ligne en fin de chaîne
    ligne_sans_fin = ligne.rstrip("\r\n")
    champs_bruts = ligne_sans_fin.split(";")

    champs_propres = []
    for champ in champs_bruts:
        champ_propre = champ.strip()
        champ_propre = champ_propre.strip('"')
        champs_propres.append(champ_propre)

    return champs_propres


def est_entier(texte):
    """Renvoie True si texte est un entier valide (ex: '58', '-1'), sinon False."""
    # On enlève les espaces autour
    chaine = texte.strip()

    # Chaîne vide -> pas un entier
    if chaine == "":
        return False

    # Cas d'un nombre négatif : on vérifie ce qu'il y a après '-'
    if chaine.startswith("-"):
        reste = chaine[1:]
        if reste == "":
            return False
        return reste.isdigit()

    # Cas d'un nombre positif ou nul
    return chaine.isdigit()


def numero_mois(abrev):
    """Renvoie le numéro du mois (1 à 12) pour une abréviation comme 'may'."""
    cle = abrev.strip().lower()

    # On cherche la position dans MOIS avec une boucle simple
    position = 0
    for mois in MOIS:
        if mois == cle:
            return position + 1
        position = position + 1

    # Si on n'a rien trouvé, on lève une erreur
    raise ValueError("Abréviation de mois inconnue : " + abrev)


def trier_mois(abrevs):
    """Trie une liste d'abréviations de mois dans l'ordre calendaire."""
    # sorted() utilise numero_mois() pour comparer les mois de 1 à 12
    return sorted(abrevs, key=numero_mois)


# --- Fonctions de la prochaine branche (stubs en attente) ---


def fiche_contact(codebook, entete, valeurs):
    return 0


def histogramme_texte(effectifs, largeur):
    return 0
