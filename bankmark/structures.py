from collections import Counter, defaultdict
from dataclasses import dataclass, field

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
    # init=False évite de devoir passer 'numero' au constructeur
    numero: int = field(default=0, init=False)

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


def repartition_souscriptions(contacts):
    """Compte les contacts 'Oui' et 'Non' avec collections.Counter."""
    compteur = Counter()

    for contact in contacts:
        if contact.souscrit:
            compteur["Oui"] = compteur["Oui"] + 1
        else:
            compteur["Non"] = compteur["Non"] + 1

    return compteur


def index_par_mois(contacts):
    """Construit index[mois][libelle_souscription] = [identifiants...]."""
    index = defaultdict(lambda: defaultdict(list))

    for contact in contacts:
        mois_num = contact.mois
        if contact.souscrit:
            libelle = "Oui"
        else:
            libelle = "Non"
        index[mois_num][libelle].append(contact.identifiant)

    return index


def tableau_croise(contacts, colonne, codebook):
    """Calcule effectif et taux de souscription pour chaque modalité d'une colonne."""
    # On récupère le dictionnaire de traduction des modalités si disponible
    modalites_fr = None
    if codebook is not None and colonne in codebook:
        _, modalites_fr = codebook[colonne]

    totaux = Counter()
    souscriptions = Counter()

    for contact in contacts:
        valeur_brute = str(contact.valeurs.get(colonne, ""))

        # On traduit la modalité en français si le codebook le permet
        if modalites_fr is not None and valeur_brute in modalites_fr:
            libelle = modalites_fr[valeur_brute]
        else:
            libelle = valeur_brute

        totaux[libelle] = totaux[libelle] + 1
        if contact.souscrit:
            souscriptions[libelle] = souscriptions[libelle] + 1

    resultat = {}
    for libelle, effectif in totaux.items():
        nb_oui = souscriptions[libelle]
        if effectif > 0:
            taux = nb_oui / effectif
        else:
            taux = 0.0

        resultat[libelle] = {
            "effectif": effectif,
            "souscriptions": nb_oui,
            "taux": taux,
        }

    return resultat


def classement_professions(contacts, effectif_min=500):
    """Classe les professions (effectif >= effectif_min) par taux décroissant puis nom."""
    totaux = Counter()
    souscriptions = Counter()

    for contact in contacts:
        profession = str(contact.valeurs.get("job", ""))
        totaux[profession] = totaux[profession] + 1
        if contact.souscrit:
            souscriptions[profession] = souscriptions[profession] + 1

    lignes_classement = []
    for profession, effectif in totaux.items():
        # On garde uniquement les professions assez représentées
        if effectif < effectif_min:
            continue

        nb_oui = souscriptions[profession]
        taux = nb_oui / effectif
        lignes_classement.append((profession, effectif, taux))

    # Tri par taux décroissant (-taux), puis par nom croissant (profession)
    lignes_classement.sort(key=lambda item: (-item[2], item[0]))
    return lignes_classement

def vers_matrice(contacts):
    return np.empty((0, 7), dtype=np.int64), np.empty((0,), dtype=np.int64)


def apercu_numpy(X, y):
    return {}