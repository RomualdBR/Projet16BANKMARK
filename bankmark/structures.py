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
    """Convertit la liste de Contact en matrices NumPy X (N, 7) et y (N,)."""
    nb_contacts = len(contacts)

    # Cas vide : on renvoie des tableaux vides avec les bonnes formes et types
    if nb_contacts == 0:
        X_vide = np.empty((0, len(COLONNES_NUMERIQUES)), dtype=np.int64)
        y_vide = np.empty((0,), dtype=np.int64)
        return X_vide, y_vide

    lignes_X = []
    valeurs_y = []

    for contact in contacts:
        ligne = []
        # On extrait les 7 colonnes numériques dans l'ordre exact attendu
        for colonne in COLONNES_NUMERIQUES:
            valeur = contact.valeurs.get(colonne, 0)
            if est_entier(str(valeur)):
                ligne.append(int(valeur))
            else:
                ligne.append(0)
        lignes_X.append(ligne)

        # Cible binaire : 1 si souscrit, 0 sinon
        if contact.souscrit:
            valeurs_y.append(1)
        else:
            valeurs_y.append(0)

    X = np.array(lignes_X, dtype=np.int64)
    y = np.array(valeurs_y, dtype=np.int64)
    return X, y


def apercu_numpy(X, y):
    """Retourne un résumé simple des tableaux NumPy X et y."""
    nb_lignes = len(y)

    # Taux global de souscription
    if nb_lignes > 0:
        taux_souscription = float(np.mean(y))
    else:
        taux_souscription = 0.0

    # Effectifs des classes 0 et 1 avec np.bincount
    if nb_lignes > 0:
        effectifs_y = np.bincount(y, minlength=2).tolist()
    else:
        effectifs_y = [0, 0]

    # Colonne d'index 5 dans COLONNES_NUMERIQUES correspond à 'pdays'
    if X.shape[0] > 0 and X.shape[1] > 5:
        jamais_recontactes = int(np.count_nonzero(X[:, 5] == -1))
    else:
        jamais_recontactes = 0

    # Colonne d'index 1 dans COLONNES_NUMERIQUES correspond à 'balance' (solde)
    if X.shape[0] > 0 and X.shape[1] > 1:
        solde_min = int(np.min(X[:, 1]))
        solde_max = int(np.max(X[:, 1]))
    else:
        solde_min = 0
        solde_max = 0

    return {
        "forme X": X.shape,
        "dtype": str(X.dtype),
        "taux_souscription": round(taux_souscription, 3),
        "effectifs_y": effectifs_y,
        "jamais_recontactes": jamais_recontactes,
        "solde_min": solde_min,
        "solde_max": solde_max,
    }