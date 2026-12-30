import timeit

import numpy as np

from bankmark import moteur_boucles, moteur_numpy
from bankmark.structures import COLONNES_NUMERIQUES

# Registre commun des deux moteurs (même interface)
MOTEURS = {
    "boucles": moteur_boucles,
    "numpy": moteur_numpy,
}


def synthese(moteur, X, y):
    """Calcule un résumé statistique en utilisant le moteur passé en paramètre."""
    # Colonne 0 = age, colonne 3 = duration (selon COLONNES_NUMERIQUES)
    ages = X[:, 0]
    durees = X[:, 3]

    age_moyen = moteur.moyenne(ages)
    ecart_type_age = moteur.ecart_type(ages)
    taux = moteur.taux_souscription(y)

    # Durée moyenne d'appel selon que le client a souscrit (1) ou non (0)
    moyennes_duree = moteur.moyenne_par_groupe(durees, y)
    duree_souscripteurs = moyennes_duree.get(1, 0.0)

    # Corrélations de toutes les colonnes numériques avec y
    corrs = moteur.correlations_colonnes(X, y)

    # On cherche l'indice de la variable la plus corrélée en valeur absolue
    indice_max = 0
    valeur_max = -1.0
    for index, r in enumerate(corrs):
        r_abs = abs(float(r))
        if r_abs > valeur_max:
            valeur_max = r_abs
            indice_max = index

    variable_max = COLONNES_NUMERIQUES[indice_max]
    corr_max = float(corrs[indice_max])

    return {
        "age_moyen": round(float(age_moyen), 2),
        "ecart_type_age": round(float(ecart_type_age), 2),
        "taux_souscription": round(float(taux), 3),
        "variable_plus_correlee": variable_max,
        "correlation": round(corr_max, 3),
        "duree_moyenne_souscripteurs": round(float(duree_souscripteurs), 1),
    }


def facteurs_principaux(X, y, libelles, k=7):
    """Classe les variables par corrélation absolue décroissante avec np.argsort."""
    corrs = moteur_numpy.correlations_colonnes(X, y)
    if len(corrs) == 0:
        return []

    # np.argsort trie du plus petit au plus grand ; [::-1] inverse l'ordre
    ordre = np.argsort(np.abs(corrs))[::-1]

    resultats = []
    limite = min(k, len(ordre))
    for i in range(limite):
        idx = int(ordre[i])
        colonne = COLONNES_NUMERIQUES[idx]
        if colonne in libelles:
            libelle = libelles[colonne]
        else:
            libelle = colonne
        resultats.append((colonne, libelle, float(corrs[idx])))

    return resultats


def chronometrer(X, y, repetitions=3):
    """Compare moteur_boucles et moteur_numpy sur X/y répétés 3 fois (~135k lignes)."""
    # np.tile duplique verticalement 3 fois les lignes (et garde les 7 colonnes)
    X_grand = np.tile(X, (3, 1))
    y_grand = np.tile(y, 3)

    # On utilise timeit.repeat pour mesurer proprement chaque moteur
    temps_boucles_liste = timeit.repeat(
        stmt=lambda: moteur_boucles.correlations_colonnes(X_grand, y_grand),
        number=1,
        repeat=repetitions,
    )
    temps_numpy_liste = timeit.repeat(
        stmt=lambda: moteur_numpy.correlations_colonnes(X_grand, y_grand),
        number=1,
        repeat=repetitions,
    )

    temps_boucles = min(temps_boucles_liste)
    temps_numpy = min(temps_numpy_liste)

    if temps_numpy > 0:
        acceleration = temps_boucles / temps_numpy
    else:
        acceleration = 0.0

    return {
        "lignes": int(X_grand.shape[0]),
        "boucles_s": temps_boucles,
        "numpy_s": temps_numpy,
        "acceleration": acceleration,
    }