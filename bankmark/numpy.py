import numpy as np


def moyenne(valeurs):
    """Calcule la moyenne avec np.mean."""
    tableau = np.asarray(valeurs, dtype=np.float64)
    if tableau.size == 0:
        return 0.0
    return float(np.mean(tableau))


def ecart_type(valeurs):
    """Calcule l'écart-type de population (ddof=0) avec np.std."""
    tableau = np.asarray(valeurs, dtype=np.float64)
    if tableau.size == 0:
        return 0.0
    return float(np.std(tableau))


def moyenne_par_groupe(valeurs, groupes):
    """Calcule la moyenne par groupe avec np.unique et np.bincount(weights=...)."""
    val_arr = np.asarray(valeurs, dtype=np.float64)
    grp_arr = np.asarray(groupes)

    if val_arr.size == 0:
        return {}

    # Associe chaque groupe unique à un indice entier 0, 1, 2...
    uniques, indices = np.unique(grp_arr, return_inverse=True)

    # Somme et effectif par groupe en une passe vectorisée
    sommes = np.bincount(indices, weights=val_arr)
    compteurs = np.bincount(indices)

    moyennes = sommes / compteurs

    resultats = {}
    for groupe, moy in zip(uniques.tolist(), moyennes.tolist()):
        resultats[groupe] = float(moy)

    return resultats


def taux_souscription(y):
    """Calcule la part des contacts ayant souscrit (y == 1) avec un masque."""
    y_arr = np.asarray(y)
    if y_arr.size == 0:
        return 0.0
    masque = y_arr == 1
    return float(masque.mean())


def correlation(x, y):
    return 0.0


def correlations_colonnes(X, y):
    return np.array([], dtype=np.float64)