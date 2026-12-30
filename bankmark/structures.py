from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from bankmark.texte import est_entier, numero_mois

# Les 7 colonnes numériques attendues dans l'ordre exact pour la matrice NumPy X
COLONNES_NUMERIQUES = (
    "age",
    "balance",
    "day",
    "duration",
    "campaign",
    "pdays",
    "previous",
)


@dataclass(frozen=True)
class Contact:
    """Représente un contact bancaire de manière immuable (frozen=True)."""

    identifiant: str
    valeurs: dict[str, object]
    souscrit: bool
    # init=False car ce champ est calculé automatiquement dans __post_init__
    numero: int = 0

    def __post_init__(self):
        # On extrait le numéro après le 'C' dans 'C1', 'C2', etc.
        texte_numero = self.identifiant.strip()
        if texte_numero.startswith("C") or texte_numero.startswith("c"):
            texte_numero = texte_numero[1:]

        if est_entier(texte_numero):
            numero_calcule = int(texte_numero)
        else:
            numero_calcule = 0

        # Comme la dataclass est frozen=True, on utilise object.__setattr__
        object.__setattr__(self, "numero", numero_calcule)

    def champ(self, nom):
        """Retourne la valeur d'une colonne par son nom."""
        return self.valeurs[nom]

    @property
    def mois(self):
        """Retourne le numéro du mois (1 à 12) du dernier contact."""
        valeur_mois = self.valeurs.get("month", "")
        return numero_mois(str(valeur_mois))


def depuis_lignes(entete, lignes):
    """Convertit des lignes découpées en liste d'objets Contact."""
    contacts = []

    # On retrouve l'index de la colonne cible 'y' si elle est présente
    if "y" in entete:
        index_y = entete.index("y")
    else:
        index_y = None

    numero_ligne = 1
    for ligne in lignes:
        # On ignore les lignes vides
        if len(ligne) == 0:
            continue

        valeurs = {}
        # On associe chaque nom de colonne à sa valeur
        for index, colonne in enumerate(entete):
            if index < len(ligne):
                valeur = ligne[index]
            else:
                valeur = ""

            # Les 7 variables numériques sont converties en int si possible
            if colonne in COLONNES_NUMERIQUES and est_entier(valeur):
                valeurs[colonne] = int(valeur)
            else:
                valeurs[colonne] = valeur

        # Détermine si le client a souscrit ('yes' -> True)
        if index_y is not None and index_y < len(ligne):
            valeur_y = ligne[index_y].strip().lower()
            souscrit = valeur_y in {"yes", "oui", "1", "true"}
        else:
            souscrit = False

        identifiant = "C" + str(numero_ligne)
        contact = Contact(
            identifiant=identifiant,
            valeurs=valeurs,
            souscrit=souscrit,
        )
        contacts.append(contact)
        numero_ligne = numero_ligne + 1

    return contacts


# --- Fonctions des prochaines branches de la Phase 2 (stubs en attente) ---

def repartition_souscriptions(contacts):
    return Counter()


def index_par_mois(contacts):
    return defaultdict(dict)


def tableau_croise(contacts, colonne, codebook):
    return {}


def classement_professions(contacts, effectif_min=500):
    return []


def vers_matrice(contacts):
    return np.empty((0, 7), dtype=np.int64), np.empty((0,), dtype=np.int64)


def apercu_numpy(X, y):
    return {}