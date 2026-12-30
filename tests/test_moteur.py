# tests/test_moteurs.py
"""Tests de cohérence entre moteur_boucles et moteur_numpy."""

import numpy as np

from bankmark import moteur_boucles, moteur_numpy
from bankmark.chargement import charger_codebook, charger_contacts
from bankmark.structures import apercu_numpy, vers_matrice


def test_egalite_moteurs(fichier_codebook, fichier_csv):
    codebook = charger_codebook(fichier_codebook)
    contacts, qualite = charger_contacts(fichier_csv, codebook, membre="bank-full.csv")

    assert qualite["valides"] == 3
    assert qualite["rejets"] == 0
    assert qualite["inconnus"] == {"poutcome": 2, "job": 1}

    X, y = vers_matrice(contacts)
    assert X.shape == (3, 7)
    assert y.shape == (3,)
    assert str(X.dtype) == "int64"

    apercu = apercu_numpy(X, y)
    assert apercu["jamais_recontactes"] == 2
    assert apercu["effectifs_y"] == [2, 1]

    ages = X[:, 0].tolist()
    groupes = y.tolist()

    assert np.isclose(
        moteur_boucles.moyenne(ages),
        moteur_numpy.moyenne(ages),
    )
    assert np.isclose(
        moteur_boucles.ecart_type(ages),
        moteur_numpy.ecart_type(ages),
    )
    assert np.isclose(
        moteur_boucles.taux_souscription(y),
        moteur_numpy.taux_souscription(y),
    )

    grp_boucles = moteur_boucles.moyenne_par_groupe(ages, groupes)
    grp_numpy = moteur_numpy.moyenne_par_groupe(ages, groupes)
    for cle in grp_boucles:
        assert np.isclose(grp_boucles[cle], grp_numpy[cle])

    corrs_boucles = moteur_boucles.correlations_colonnes(X.tolist(), y.tolist())
    corrs_numpy = moteur_numpy.correlations_colonnes(X, y)
    assert np.allclose(corrs_boucles, corrs_numpy)


def test_matrices_vides():
    X, y = vers_matrice([])
    assert X.shape == (0, 7)
    assert y.shape == (0,)

    apercu = apercu_numpy(X, y)
    assert apercu["effectifs_y"] == [0, 0]
    assert apercu["jamais_recontactes"] == 0
    assert apercu["solde_min"] == 0
    assert apercu["solde_max"] == 0