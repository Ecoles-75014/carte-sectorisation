# Carte de la sectorisation scolaire du 14e arrondissement

Site de cartes et de statistiques sur les écoles publiques parisiennes, centré sur le projet de sectorisation présenté par la mairie du 14e en novembre 2026 (présentations GT1 A et GT1 B).

- **Site en ligne** : <https://ecoles-75014.github.io/carte-sectorisation/>
- **Version hors ligne** (un seul fichier, sans connexion) : [`telechargement/carte-sectorisation-14e-statique.html`](telechargement/carte-sectorisation-14e-statique.html)
- **Toutes les données en tableur Excel** : [`telechargement/donnees-carte-sectorisation-14e.xlsx`](telechargement/donnees-carte-sectorisation-14e.xlsx)
- **Signaler une erreur** : onglet « Signaler une erreur » du site, ou [tickets GitHub](https://github.com/Ecoles-75014/carte-sectorisation/issues)

Publié par le **Collectif écoles du 14ème en lutte**. Ce n'est pas un document officiel : les secteurs 2027 sont reconstitués à partir des cartes de la mairie et les effectifs par îlot sont des ordres de grandeur.

## Ce que contient le site

Le site tient en une seule page, organisée en onglets.

| Onglet | Contenu |
|---|---|
| **Carte de sectorisation modifiable** | Secteurs actuels (2026-2027), secteurs 2027 reconstitués d'après la mairie, et un « scénario alternatif » que chacun peut construire en rattachant des îlots à d'autres écoles. Effectifs estimés par école, carroyage INSEE 200 m (population ou indicateurs socio-économiques), noms de rues. Export et import du scénario (JSON ou GeoJSON pour QGIS). |
| **Paris par arrondissement** | Carte des 20 arrondissements pour une dizaine d'indicateurs (enfants de 2 à 10 ans, naissances, écoles pour 1 000 enfants, taille des écoles, classes ouvertes, part du public, investissements localisés…), par année ou en évolution, avec fiche détaillée et graphique par arrondissement. |
| **Statistiques** | Comparaison avec les grandes villes et entre arrondissements, naissances et effectifs du 14e, enfants recensés et élèves inscrits, budget du premier degré de la Ville (2009-2024). |
| **Fact checking** | Vérification ligne par ligne des tableaux de la mairie, élèves déplacés annoncés comparés à la reconstitution, travaux de Maurice Rouvier et ouverture de l'école Pinard. |
| **Méthode et sources** | Méthode de reconstitution, limites, et liste complète des sources avec leur date de consultation. |
| **À propos** | Éditeur, contact, licences, attribution des données, version hors ligne. |
| **Signaler une erreur** | Formulaire qui ouvre un ticket GitHub prérempli (ou produit un texte à copier). |

## Organisation du dépôt

```
index.html                                         le site complet (HTML, CSS, JavaScript et données)
telechargement/carte-sectorisation-14e-statique.html   version hors ligne, régénérée à chaque mise à jour
telechargement/donnees-carte-sectorisation-14e.xlsx    toutes les données en tableur (outils/export_excel.py)
outils/export_excel.py                                 génère le tableur à partir d'index.html
.github/ISSUE_TEMPLATE/signalement.yml             formulaire de ticket « Signaler une erreur »
LICENSE, LICENCES.md                               licences du code, des données et des textes
docs/MAINTENANCE.md                                guide de maintenance (structure du code, données, conventions, publication)
.nojekyll                                          sert index.html tel quel sur GitHub Pages
```

Il n'y a ni étape de compilation ni dépendance à installer : `index.html` s'ouvre directement dans un navigateur. Les données sont intégrées dans la page, et la seule bibliothèque externe est d3 7.9.0 (chargée depuis cdnjs).

Pour modifier le site, mettre à jour une donnée ou régénérer la version hors ligne, voir le **[guide de maintenance](docs/MAINTENANCE.md)**.

## Sources

Open data Ville de Paris (secteurs scolaires, établissements, comptes administratifs et annexes « Investissement localisé »), Apur (emprises des équipements et emprise bâtie), INSEE (Filosofi 2019 carroyé à 200 m, recensements, état civil, indice des prix), IGN (BD TOPO, ADMIN EXPRESS, géocodage), ministère de l'Éducation nationale (DEPP, effectifs par école et annuaire), DGFiP-Etalab (cadastre), et présentations GT1 A et B de la mairie du 14e (citées, non reproduites). La liste détaillée, avec l'usage de chaque source et sa date de consultation, est dans l'onglet « Méthode et sources » du site.

## Licences

Code sous licence MIT, données produites pour la carte sous ODbL 1.0, textes et analyses sous CC BY 4.0 (en citant « Collectif écoles du 14ème en lutte ») : voir [`LICENSE`](LICENSE) et [`LICENCES.md`](LICENCES.md).
