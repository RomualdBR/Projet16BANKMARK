import math


def moyenne(valeurs):
    """Calcule la moyenne arithmétique d'une séquence avec une boucle."""
    total = 0.0
    compteur = 0

    for valeur in valeurs:
        total = total + float(valeur)
        compteur = compteur + 1

    if compteur == 0:
        return 0.0

    return total / compteur


def ecart_type(valeurs):
    """Calcule l'écart-type de population (ddof=0) avec des boucles."""
    liste = []
    for valeur in valeurs:
        liste.append(float(valeur))

    n = len(liste)
    if n == 0:
        return 0.0

    moy = moyenne(liste)
    somme_carres = 0.0

    for valeur in liste:
        ecart = valeur - moy
        somme_carres = somme_carres + (ecart * ecart)

    variance = somme_carres / n
    return math.sqrt(variance)


def moyenne_par_groupe(valeurs, groupes):
    """Retourne un dictionnaire {groupe: moyenne_des_valeurs} avec des boucles."""
    sommes = {}
    compteurs = {}

    # On accumule somme et effectif pour chaque groupe
    for valeur, groupe in zip(valeurs, groupes):
        if groupe not in sommes:
            sommes[groupe] = 0.0
            compteurs[groupe] = 0
        sommes[groupe] = sommes[groupe] + float(valeur)
        compteurs[groupe] = compteurs[groupe] + 1

    # On calcule la moyenne finale de chaque groupe
    resultats = {}
    for groupe in sommes:
        resultats[groupe] = sommes[groupe] / compteurs[groupe]

    return resultats


def taux_souscription(y):
    """Calcule la proportion de valeurs égales à 1 dans y."""
    total = 0
    souscrits = 0

    for valeur in y:
        total = total + 1
        if int(valeur) == 1:
            souscrits = souscrits + 1

    if total == 0:
        return 0.0

    return souscrits / total



def correlation(x, y):
    return 0.0


def correlations_colonnes(X, y):
    return []