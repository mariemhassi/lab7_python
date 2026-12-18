"""taches.py : gestion de tâches par composition de mixins."""

import copy
import datetime


# ---------------------------------------------------------------------------
# Mixin 1 : validation automatique du titre
# ---------------------------------------------------------------------------
class ValidationMixin:
    @property
    def titre(self):
        return self._titre

    @titre.setter
    def titre(self, valeur):
        # Appelé à chaque affectation (création ou modification) : le titre
        # ne peut donc jamais être vide ou absent.
        if not isinstance(valeur, str) or not valeur.strip():
            raise ValueError("Le titre est obligatoire et ne doit pas être vide.")
        self._titre = valeur.strip()


# ---------------------------------------------------------------------------
# Mixin 2 : historique des versions antérieures de la description
# ---------------------------------------------------------------------------
class HistoriqueMixin:
    def archiver_version(self):
        """Enregistre la description actuelle avant qu'elle ne soit remplacée."""
        if not hasattr(self, "_versions"):
            self._versions = []
        self._versions.append(
            (datetime.datetime.now(), copy.deepcopy(self.description))
        )

    @property
    def historique(self):
        return list(getattr(self, "_versions", []))  # copie : pas de modification externe


# ---------------------------------------------------------------------------
# Mixin 3 : journalisation des actions dans la console
# ---------------------------------------------------------------------------
class JournalisationMixin:
    def journaliser(self, action):
        maintenant = datetime.datetime.now()
        titre = getattr(self, "titre", "?")
        print(f"[{maintenant:%Y-%m-%d %H:%M:%S}] {type(self).__name__} '{titre}' : {action}")


# ---------------------------------------------------------------------------
# Classe principale : composition des trois mixins
# ---------------------------------------------------------------------------
class Tâche(ValidationMixin, HistoriqueMixin, JournalisationMixin):
    def __init__(self, titre, description=""):
        if not isinstance(description, str):
            raise TypeError("La description doit être une chaîne de caractères.")
        self.titre = titre                       # validé par ValidationMixin
        self.description = description
        self.date_creation = datetime.datetime.now()
        self.journaliser("création")

    def mettre_a_jour(self, description):
        if not isinstance(description, str):
            raise TypeError("La description doit être une chaîne de caractères.")
        if description == self.description:
            self.journaliser("mise à jour ignorée (description identique)")
            return
        self.archiver_version()                  # HistoriqueMixin
        self.description = description
        self.journaliser("mise à jour de la description")  # JournalisationMixin

    def afficher_historique(self):
        print(f"Historique de '{self.titre}' :")
        if not self.historique:
            print("  Aucune version antérieure.")
            return
        for numero, (moment, ancienne) in enumerate(self.historique, start=1):
            print(f"  Version {numero} (remplacée le {moment:%Y-%m-%d %H:%M:%S}) : {ancienne}")


# ---------------------------------------------------------------------------
# Démonstration
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    t = Tâche("Préparer la réunion", "Version initiale")
    t.mettre_a_jour("Ajouter l'ordre du jour")
    t.mettre_a_jour("Ajouter l'ordre du jour et les documents")
    t.mettre_a_jour("Ajouter l'ordre du jour et les documents")  # identique : ignorée

    print()
    t.afficher_historique()
    print("Description actuelle :", t.description)

    print()
    try:
        Tâche("   ")
    except ValueError as e:
        print("Erreur à la création:", e)

    try:
        t.titre = ""
    except ValueError as e:
        print("Erreur à la modification:", e)