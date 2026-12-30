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
    """Calcule le coefficient de corrélation de Pearson entre x et y."""
    x_arr = np.asarray(x, dtype=np.float64)
    y_arr = np.asarray(y, dtype=np.float64)

    if x_arr.size == 0 or x_arr.shape != y_arr.shape:
        return 0.0

    # Centrage autour de la moyenne
    dx = x_arr - np.mean(x_arr)
    dy = y_arr - np.mean(y_arr)

    denominateur = np.sqrt(np.sum(dx * dx) * np.sum(dy * dy))
    if denominateur == 0.0:
        return 0.0

    return float(np.dot(dx, dy) / denominateur)


def correlations_colonnes(X, y):
    """Calcule les 7 corrélations (X vs y) en une fois avec broadcasting et @."""
    X_arr = np.asarray(X, dtype=np.float64)
    y_arr = np.asarray(y, dtype=np.float64)

    if X_arr.size == 0 or y_arr.size == 0:
        return np.array([], dtype=np.float64)

    # Broadcasting : (N, 7) - (7,) centre chaque colonne de X
    dX = X_arr - np.mean(X_arr, axis=0)
    dy = y_arr - np.mean(y_arr)

    # Produit matriciel : (7, N) @ (N,) -> (7,)
    numerateurs = dX.T @ dy

    # Normes par colonne de dX et norme de dy
    normes_X = np.sqrt(np.sum(dX * dX, axis=0))
    norme_y = np.sqrt(np.sum(dy * dy))

    denominateurs = normes_X * norme_y

    # Évite la division par zéro si une colonne est constante
    resultats = np.zeros(X_arr.shape[1], dtype=np.float64)
    masque = denominateurs != 0.0
    resultats[masque] = numerateurs[masque] / denominateurs[masque]

    return resultats