# PharmaSearch by MedInStock

[English](README.md) · [API](docs/api.md) · [Format du référentiel](docs/catalogues.md) · [Évaluation](docs/evaluation.md)

PharmaSearch recherche un **libellé de médicament** dans un référentiel local. Il comprend les noms de spécialités, les dénominations communes internationales (DCI), les synonymes déclarés et certaines formulations en français, anglais et espagnol. Python 3.11 ou plus récent suffit. La recherche fonctionne hors connexion, sans compte, clé, serveur, modèle ni catalogue commercial.

**La version 0.1.0 est expérimentale.** Une correspondance désigne uniquement une fiche de votre fichier. Elle ne démontre ni équivalence thérapeutique, ni indication, ni posologie, ni possibilité de substitution, ni disponibilité. Une personne qualifiée doit vérifier le produit et la source. N’utilisez pas ce composant pour prendre une décision de soins.

## Essai avec des données fictives

À la racine du dépôt, dans un environnement Python vierge, exécutez les commandes suivantes. L’installation depuis les sources peut télécharger l’outil de construction.

```sh
python -m pip install .
python examples/lookup.py
python -m pharmasearch examples/catalog.json --check
```

Pour installer hors ligne le wheel contrôlé, depuis son dossier, utilisez `python -m pip install --no-index --no-deps ./pharmasearch-0.1.0-py3-none-any.whl`.

```python
from pharmasearch import Catalog

catalogue = Catalog.load("examples/catalog.json")
resultat = catalogue.search("Zéfalyne 0,025 g cp")
print(resultat.status, resultat.selected_id)  # match a25
print(catalogue.search("Zefalyne").status)  # ambiguous
print(catalogue.search("Zefalyne 75 mg cp").status)  # incompatible
```

| État | Interprétation | Exemple fictif |
| --- | --- | --- |
| `match` | Une seule fiche répond aux critères complets, ou son identifiant est exact | `#a25` |
| `review` | Une piste à contrôler, notamment après une faute, une phrase ou un détail manquant | `Qui peut me dépanner avec Zefalyne 25 mg cp ?` |
| `ambiguous` | Plusieurs fiches compatibles, même avec `limit=1` | `Zefalyne cp` |
| `incompatible` | Les noms sont connus, mais les critères excluent les fiches | `Lunexil 10 mg/ml sirop` |
| `invalid` | Syntaxe non prise en charge ou quantité ambiguë | `Zefalyne 1,000 mg cp` |
| `unknown` | Aucune piste dans ce fichier | `zzqx` |

Seul `match` renseigne `selected_id`. Le score ordonne les résultats et ne mesure aucune probabilité. Les doses d’une association restent attachées à leurs principes actifs. Inverser deux doses bloque le rapprochement. Consultez `resultat.excluded` pour les motifs de rejet et `resultat.candidates` pour les éléments concordants ou à vérifier.

## Intégration

1. Préparez un fichier JSON UTF-8 selon [le schéma documenté](docs/catalogues.md). Séparez les marchés et déclarez uniquement les synonymes vérifiés.
2. Validez-le avec `python -m pharmasearch mon-fichier.json --check`. Aucun téléchargement automatique de données n’a lieu.
3. Lancez `python -m pharmasearch mon-fichier.json`. Saisissez un libellé par ligne. La sortie contient un objet JSON par ligne. `--exact` désactive les suggestions orthographiques.
4. Pour la [BDPM française](https://base-donnees-publique.medicaments.gouv.fr/telechargement), le lecteur CIS conserve les libellés d’origine pour revue. Vérifiez séparément composition, teneur, forme, droits et actualité.

Les fichiers d’exemple sont intégralement synthétiques. N’envoyez jamais de requêtes réelles, d’ordonnances, de données patient ou de catalogues privés avec un signalement. Le logiciel n’enregistre pas les saisies. L’application qui l’utilise reste responsable de ses propres journaux.

## Vérification et contributions

```sh
python -m unittest discover -s tests -v
python -m benchmarks.run --size 1000 --runs 30
```

Les 36 scénarios et les 384 demandes simulées vérifient des comportements ciblés. Aucun taux de réussite en pharmacie réelle ne peut en être déduit. Voir [l’architecture](docs/architecture.md), [les limites](docs/evaluation.md), [les règles de contribution](CONTRIBUTING.md) et [la sécurité](SECURITY.md).

Le projet adapte des travaux de recherche de libellés réalisés pour MedInStock. Son historique et son interface Python lui sont propres. Les contributions en français et en anglais sont bienvenues. [Licence Apache 2.0](LICENSE) et [notice](NOTICE). Les droits des données restent distincts.
