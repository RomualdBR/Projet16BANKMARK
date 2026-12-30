# bankmark/exceptions.py
class BankMarkErreur(Exception):
    """Erreur racine du projet BankMark."""


class FichierDonneesErreur(BankMarkErreur):
    """Erreur d'accès, de format ou de lecture d'un fichier/archive."""


class LigneInvalideErreur(BankMarkErreur):
    """Ligne rejetée lors de la validation métier."""

    def __init__(self, numero: int, motif: str) -> None:
        self.numero = numero
        self.motif = motif
        super().__init__(f"Ligne {numero} invalide : {motif}")