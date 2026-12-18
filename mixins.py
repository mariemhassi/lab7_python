"""mixins.py : enrichir des classes avec des comportements réutilisables (Mixins)."""

import json
from abc import ABC, abstractmethod
from datetime import datetime


# ---------------------------------------------------------------------------
# Mixins de l'énoncé
# ---------------------------------------------------------------------------
class Horodatable:
    def horodatage(self):
        print(f"[LOG] Action à {datetime.now()}")


class Validable:
    def valider(self):
        if not getattr(self, "titre", None):
            raise ValueError("Titre manquant")
        print("Validation OK")


class Document(Horodatable, Validable):
    def __init__(self, titre, contenu):
        self.titre = titre
        self.contenu = contenu

    def sauvegarder(self):
        self.horodatage()
        self.valider()
        print(f"Document '{self.titre}' sauvegardé.")


# ---------------------------------------------------------------------------
# Extension 1 + 3 : mixin Serializable, avec méthode abstraite (abc.ABC)
# ---------------------------------------------------------------------------
class Serializable(ABC):
    @abstractmethod
    def donnees(self):
        """Renvoie un dictionnaire des données à sérialiser."""

    def to_json(self):
        return json.dumps(self.donnees(), ensure_ascii=False)


# ---------------------------------------------------------------------------
# Extension 2 : mixin Historisable
# ---------------------------------------------------------------------------
class Historisable:
    def noter(self, action):
        if not hasattr(self, "_historique"):
            self._historique = []
        horodatage = datetime.now().isoformat(timespec="seconds")
        self._historique.append((horodatage, action))

    @property
    def historique(self):
        return list(getattr(self, "_historique", []))  # copie : pas de modification externe


# ---------------------------------------------------------------------------
# Classe qui combine tous les mixins
# ---------------------------------------------------------------------------
class DocumentComplet(Horodatable, Validable, Serializable, Historisable):
    def __init__(self, titre, contenu):
        self.titre = titre
        self.contenu = contenu

    def donnees(self):  # exigé par Serializable (méthode abstraite)
        return {"titre": self.titre, "contenu": self.contenu}

    def sauvegarder(self):
        self.horodatage()
        self.valider()
        self.noter("sauvegarde")
        print(f"Document '{self.titre}' sauvegardé.")


# ---------------------------------------------------------------------------
# Démonstration
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== Exemple de l'énoncé ===")
    doc = Document("Rapport", "Contenu important")
    doc.sauvegarder()

    print("\n=== Document avec tous les mixins ===")
    complet = DocumentComplet("Rapport", "Contenu important")
    complet.sauvegarder()
    complet.noter("relecture")
    print(complet.to_json())
    print("Historique :")
    for horo, action in complet.historique:
        print(f"  {horo} - {action}")

    print("\n=== Validation qui échoue ===")
    try:
        DocumentComplet("", "Sans titre").sauvegarder()
    except ValueError as e:
        print("Erreur:", e)

    print("\n=== Mixin abstrait ===")
    class Incomplet(Serializable):
        pass

    try:
        Incomplet()
    except TypeError:
        print("Erreur: impossible d'instancier une classe qui n'implémente pas donnees()")

    print("\nOrdre de résolution (MRO) :")
    print([c.__name__ for c in DocumentComplet.__mro__])