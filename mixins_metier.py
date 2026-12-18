"""mixins_metier.py : journalisation, historique, sérialisation et exports par mixins."""

import csv
import io
import json
import xml.etree.ElementTree as ET
from datetime import datetime


# ---------------------------------------------------------------------------
# Mixins de l'énoncé (corrigés)
# ---------------------------------------------------------------------------
class Serializable:
    _CHAMPS_EXCLUS = ("historique",)

    def donnees(self):
        """Champs métier publics (sans l'historique ni les attributs privés)."""
        return {
            k: v for k, v in vars(self).items()
            if k not in self._CHAMPS_EXCLUS and not k.startswith("_")
        }

    def to_json(self):
        return json.dumps(self.donnees(), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str):
        return cls(**json.loads(json_str))


class Historisable:
    def __init__(self):
        self.historique = []

    def enregistrer_etat(self):
        etat = {k: v for k, v in vars(self).items() if k != "historique"}
        self.historique.append((datetime.now(), etat))


class Journalisable:
    def journaliser(self, message):
        print(f"[Journal] {datetime.now()}: {message}")


class Contrat(Serializable, Historisable, Journalisable):
    def __init__(self, id, description):
        Historisable.__init__(self)
        self.id = id
        self.description = description

    def modifier(self, nouvelle_desc):
        self.journaliser(f"Modification du contrat {self.id}")
        self.enregistrer_etat()
        self.description = nouvelle_desc


# ---------------------------------------------------------------------------
# Extension 1 : mixin Horodatable (timestamp des opérations)
# ---------------------------------------------------------------------------
class Horodatable:
    def horodater(self, operation):
        if not hasattr(self, "_horodatages"):
            self._horodatages = []
        moment = datetime.now()
        self._horodatages.append((moment, operation))
        return moment

    @property
    def horodatages(self):
        return list(getattr(self, "_horodatages", []))


# ---------------------------------------------------------------------------
# Extension 2 : mixins d'export CSV et XML (supposent une méthode donnees())
# ---------------------------------------------------------------------------
class ExportableCSV:
    def to_csv(self):
        donnees = self.donnees()
        sortie = io.StringIO()
        writer = csv.DictWriter(sortie, fieldnames=list(donnees), lineterminator="\n")
        writer.writeheader()
        writer.writerow(donnees)
        return sortie.getvalue()


class ExportableXML:
    def to_xml(self):
        racine = ET.Element(type(self).__name__.lower())
        for cle, valeur in self.donnees().items():
            ET.SubElement(racine, cle).text = str(valeur)
        return ET.tostring(racine, encoding="unicode")


# ---------------------------------------------------------------------------
# Extension 3 : le même modèle appliqué à d'autres classes métier
# ---------------------------------------------------------------------------
class Commande(Serializable, Historisable, Journalisable, Horodatable,
               ExportableCSV, ExportableXML):
    def __init__(self, id, client, montant):
        Historisable.__init__(self)
        self.id = id
        self.client = client
        self.montant = montant

    def modifier_montant(self, nouveau_montant):
        self.journaliser(f"Modification du montant de la commande {self.id}")
        self.horodater("modification_montant")
        self.enregistrer_etat()
        self.montant = nouveau_montant


class Client(Serializable, ExportableXML):
    def __init__(self, id, nom, email):
        self.id = id
        self.nom = nom
        self.email = email


# ---------------------------------------------------------------------------
# Démonstration
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== Exemple de l'énoncé ===")
    c = Contrat(1, "Initial")
    c.modifier("Révisé")
    print(c.to_json())

    print("\n=== Historique et from_json ===")
    print("États enregistrés :", len(c.historique))
    print("Premier état :", c.historique[0][1])
    copie = Contrat.from_json(c.to_json())
    print("Copie :", copie.description, "| historique :", len(copie.historique), "état(s)")

    print("\n=== Exports du contrat (Commande en a besoin, Contrat non) ===")
    commande = Commande(10, "Alice", 120.0)
    commande.modifier_montant(150.0)
    print(commande.to_json())
    print(commande.to_csv(), end="")
    print(commande.to_xml())
    for moment, operation in commande.horodatages:
        print(f"  {moment:%Y-%m-%d %H:%M:%S} - {operation}")

    print("\n=== Client (mixins minimaux) ===")
    client = Client(1, "Bob", "bob@example.com")
    print(client.to_json())
    print(client.to_xml())