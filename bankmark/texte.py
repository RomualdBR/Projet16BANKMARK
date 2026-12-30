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


def fiche_contact(codebook, entete, valeurs, identifiant="C1"):
    """Formate une fiche texte alignée d'un contact à partir du codebook."""
    lignes = ["Fiche " + identifiant]
    paires = []

    # On associe chaque nom de colonne à sa valeur correspondante
    for colonne, valeur in zip(entete, valeurs):
        valeur_propre = valeur.strip().strip('"')

        # On cherche le libellé français et la traduction éventuelle de la valeur
        if colonne in codebook:
            libelle, modalites = codebook[colonne]
            if modalites is not None and valeur_propre in modalites:
                valeur_traduite = modalites[valeur_propre]
            else:
                valeur_traduite = valeur_propre
        else:
            libelle = colonne
            valeur_traduite = valeur_propre

        paires.append((libelle, valeur_traduite))

    # On calcule la largeur maximale des libellés pour aligner les ':'
    largeur_max = 0
    for libelle, _ in paires:
        if len(libelle) > largeur_max:
            largeur_max = len(libelle)

    # On construit chaque ligne alignée
    for libelle, valeur_traduite in paires:
        ligne_formatee = f"{libelle:<{largeur_max}} : {valeur_traduite}"
        lignes.append(ligne_formatee)

    return "\n".join(lignes)


def histogramme_texte(effectifs, largeur=25):
    """Construit un histogramme horizontal simple avec des caractères '#'."""
    if len(effectifs) == 0:
        return ""

    # On trouve le plus grand effectif pour mettre les barres à l'échelle
    maximum = 0
    for valeur in effectifs.values():
        if valeur > maximum:
            maximum = valeur

    # On calcule les largeurs d'alignement pour les étiquettes et les nombres
    largeur_cle = 0
    largeur_val = 0
    for cle, valeur in effectifs.items():
        if len(cle) > largeur_cle:
            largeur_cle = len(cle)
        texte_val = str(valeur)
        if len(texte_val) > largeur_val:
            largeur_val = len(texte_val)

    lignes = []
    for cle, valeur in effectifs.items():
        # On calcule le nombre de '#' proportionnel au maximum
        if maximum > 0 and valeur > 0:
            ratio = (valeur * largeur) / maximum
            nb_diezes = int(ratio + 0.5)
            if nb_diezes < 1:
                nb_diezes = 1
        else:
            nb_diezes = 0

        barres = "#" * nb_diezes
        ligne = f"{cle:<{largeur_cle}} | {barres:<{largeur}} | {valeur:>{largeur_val}}"
        lignes.append(ligne)

    return "\n".join(lignes)