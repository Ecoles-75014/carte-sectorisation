# Guide de maintenance

Ce guide s'adresse à celles et ceux qui modifient le site : structure de `index.html`, format des données intégrées, conventions de rédaction et de graphisme, publication et régénération de la version hors ligne.

## 1. Principe général

Tout le site est dans **un seul fichier, `index.html`** (environ 1 Mo) :

1. `<head>` : polices Google (Source Serif 4, IBM Plex Sans) et feuille de style. Les couleurs sont des variables CSS sur `:root`, redéfinies pour le thème sombre (`prefers-color-scheme` et `data-theme="dark"`).
2. `<header>` : titre, chapeau, encart « Version hors ligne » (`#hdrDl`).
3. `<nav role="tablist">` : un bouton par onglet, avec `data-t="<nom>"`.
4. Une `<section class="tab" id="t-<nom>">` par onglet. Les onglets éditoriaux (Fact checking, Statistiques, Méthode et sources, À propos, Signaler) sont écrits directement en HTML ; certains graphiques des Statistiques sont des SVG figés dans le HTML.
5. d3 7.9.0, chargé depuis cdnjs.
6. Un unique `<script>` : la constante `DATA` (une seule ligne d'environ 850 Ko), puis le code de l'application.

Le site est publié par GitHub Pages depuis la branche `main` (le fichier `.nojekyll` désactive Jekyll).

Les traitements qui ont produit les données (géoréférencement des cartes de la mairie, découpage en îlots, estimations par îlot, surfaces de cour, extraction des PDF budgétaires) ont été faits hors du dépôt avec GeoPandas, Shapely et Rasterio. **Les scripts ne sont pas versionnés** : seules les données finales, intégrées à `DATA`, le sont. La méthode est décrite dans l'onglet « Méthode et sources ».

## 2. Les onglets et le code associé

| Onglet (`data-t`) | Section | Fonctions principales |
|---|---|---|
| `carte` | `#t-carte` | `draw()` (carte), `legend()`, `drawSoc()` (carroyage socio-économique), calque IPS (`GRID==='ips'` : `ipsOf()`, `ipsTip()`, échelle `IPSSC`, écoles privées dans `gPriv`), calque captation du public (`GRID==='cap'` : `capOf()`, `capFmt()` en tranches de 10 % sans plafond, `capEnf()` enfants du secteur estimés arrondis à 10, `capTip()`, échelle `CAPSC`), `drawStreets()` (rues selon le zoom), `table()` et `totals()` (effectifs par école), `showSel()` (fiche de l'îlot), `assign()`, `fillBrush()`, `fillClosing()`, mode lasso (`drawLasso`, `inLasso`), annuler/rétablir (`undo`, `redo`, Ctrl+Z / Ctrl+Y) |
| `paris` | `#t-paris` | `pdraw()` (carte), `pscale()` et `pmid()` (échelle de couleurs), `ptitleDraw()` (cartouche), `pdetail()` et `pchart()` (fiche et graphique d'un arrondissement), `ptableInv()` (tableau des investissements) |
| `stats` | `#t-stats` | `bdraw()` (graphiques du budget du premier degré) ; le reste est du HTML statique |
| `verif` | `#t-verif` | tableau des flux annoncés et estimés, généré dans `#fluxbox` |
| `methode`, `apropos`, `signal` | | HTML statique ; formulaire de signalement : `sigBody()`, `sigUpdate()`, `signalAtom()` |

Le changement d'onglet appelle `fit()` (carte du 14e), `pfit()` (carte de Paris) ou `bdraw()` (budget), car ces dessins dépendent de la taille de leur conteneur.

### Carte de sectorisation : vues et scénario

- Niveau `LV` : `mat` (maternelle) ou `elem` (élémentaire).
- Vue `VIEW` : `r26` (secteurs actuels), `r27` (projet mairie reconstitué) ou `scen` (scénario alternatif).
- Groupe `GRP` : `AB`, `A` ou `B` (les écoles du groupe B sont listées dans `GROUPB`).
- Le scénario (`scen = {mat:{îlot: école}, elem:{…}}`) ne garde que les îlots dont l'école diffère de la situation de départ (`baseOf`). Il est enregistré dans le navigateur sous la clé `localStorage` **`secto14-scen-v2`**.
- Export : fichier `scenario-sectorisation-14e.json` au format `{format:"secto14-scenario", version:2, base:"actuel", mat, elem}`. L'import accepte aussi l'ancien format (version 1, fondé sur le projet mairie) et un GeoJSON copié depuis la carte (propriétés `atom` et `scenario`).

### Paris par arrondissement : indicateurs

Les indicateurs sont déclarés dans l'objet `PIND`. Chaque entrée précise :

| Champ | Rôle |
|---|---|
| `lab` | intitulé affiché |
| `years` | années proposées (la dernière est affichée par défaut) |
| `f(a, y)` | calcul de la valeur pour l'arrondissement `a` et l'année `y` |
| `fmt` | mise en forme de la valeur |
| `help(y)` | phrase explicative du cartouche |
| `rel` | en vue « évolution », variation en % (sinon écart en points) |
| `abs` | valeur absolue : la référence est la moyenne par arrondissement (valeur de Paris divisée par `abs`, 20 arrondissements, ou 17 unités quand Paris Centre est regroupé) |
| `inv` | inverse l'échelle de couleurs (plus haut = moins favorable, par exemple la taille des écoles) |
| `ylab`, `tab` | libellé de période, tableau complémentaire (investissements) |

Pour ajouter un indicateur : ajouter une entrée à `PIND`, puis un bouton `data-v="<clé>"` dans `#pind`.

## 3. Les données intégrées (`DATA`)

| Clé | Contenu |
|---|---|
| `mat`, `elem` | Pour chaque niveau : `atoms` (îlots, GeoJSON ; propriétés `atom`, `s26` école actuelle, `s27` école 2027 mairie, `est` enfants estimés, `insee`, `logements`), `s26` (contours des secteurs actuels), `schools` (une entrée par école : `clmax` classes maximum, `r26` effectif 2026, `proj`, `nv` nouveau secteur, `solde`, `r27m`, `eqcl` classes équivalentes, `cap` capacité, `pt` position, `ferme`) |
| `grid200m` | Carreaux INSEE 200 m du 14e (Filosofi 2019) : individus, ménages, logements sociaux, enfants estimés par niveau, niveau de vie, ménages pauvres, familles monoparentales, propriétaires, `part_14e`, `i_est_200` (carreau estimé par secret statistique) |
| `flows` | Flux d'élèves par flèche : groupe, niveau, école de départ et d'arrivée, chiffre `annonce` (mairie) et `estim` (reconstitution) |
| `calib` | Calage par école : enfants INSEE 2019, effectif 2026, ratio, logements |
| `colors` | Couleur de chaque école, clé `<niveau>|<école>` |
| `extra` | `hist` (classes ouvertes 2009-2025 par école), `sites` (sites scolaires et surfaces de cour estimées) |
| `streets` | Rues du 14e : nom `n`, importance `i`, tracés `l` |
| `arr` | Contour du 14e |
| `paris` | `years` (rentrées 2010-2025), `ry` (recensements 2010, 2015, 2020, 2023), `ilYears` (2016-2025, investissements), `arr` (la ligne 0 est Paris, puis un arrondissement par ligne : `ce` enfants de 2 à 10 ans et `pc` population aux recensements ; `pub`, `priv` élèves ; `ecp`, `ecv` écoles publiques et privées sous contrat ; `cl` classes, `cm` maximum de classes ; `nai` naissances ; `ie` investissements localisés dans les écoles, `it` total des investissements localisés ; `ipP`, `ipV`, `ipT` IPS moyen des écoles publiques, privées sous contrat et de toutes les écoles pour les rentrées `ipY`, pondéré par les élèves d'élémentaire ; `ipE` écart-type des IPS des écoles publiques (Paris : moyenne des arrondissements, l'écart-type parisien étant dans `ipEParis`) ; `g` géométrie) |
| `capt` | Captation du public par école du 14e (calque « Captation du public ») : `f` facteur de correction des naissances par niveau (`mat`, `elem`), `sch` par clé `niveau|école` : `e` enfants INSEE 2019 du secteur actuel, `n` effectif 2026 (mairie). Taux = `n / (e × f)`, affiché seulement par tranche de 10 %, sans plafond depuis le 20 décembre 2026 (choix de Jérôme) ; le tableau affiche aussi `e × f` arrondi à la dizaine |
| `ips` | Indice de position sociale des écoles (DEPP), rentrées `y` = 2022 à 2024 : `ref` (moyennes de Paris `pub`, `priv`, `all` et de la France `nat`, `natPub`, `natPriv`), `sch` (écoles publiques du 14e par nom d'école : `u` UAI, `v` IPS par rentrée, `p` = école primaire dont l'IPS vaut aussi en maternelle), `priv` (écoles privées sous contrat du 14e : `n`, `u`, `pt`, `v`) |
| `budget` | Par année : dépenses de fonctionnement `eF` et d'investissement `eI` du premier degré, totaux `tF` et `tI` de la Ville et du Département |

Les noms d'écoles sont écrits comme dans l'open data de la Ville, en majuscules avec le numéro de rue entre parenthèses (`SARRETTE (34)`) : c'est la clé qui relie îlots, écoles, couleurs et flux. Les montants sont en euros constants 2025 (déflatés par l'indice des prix INSEE).

**Modifier une donnée** : `DATA` est un JSON valide sur une seule ligne. Le plus sûr est de le lire et de le réécrire avec un script (par exemple en Python : extraire la ligne qui commence par `const DATA=`, `json.loads`, modifier, `json.dumps(…, ensure_ascii=False, separators=(',',':'))`), plutôt que de l'éditer à la main.

## 4. Conventions

### Rédaction

- Tout le site est en français, avec la typographie française : espaces insécables (`&nbsp;`) avant `;`, `:`, `%`, les unités et entre les chiffres et « ans » ; guillemets « » ; séparateur de milliers par espace insécable (fonctions `fmt` et `fmt1`).
- Distinguer toujours les chiffres « mairie » (repris des présentations) des chiffres « estimés » (reconstitution), présentés comme des ordres de grandeur.
- Citer précisément la page des présentations GT1 A et B (« GT1 A, p. 33 »). Ces documents ne sont pas sous licence ouverte : on cite leurs chiffres, on ne les reproduit pas.
- Toute nouvelle source est ajoutée au tableau de l'onglet « Méthode et sources » (source, producteur, usage, date de consultation) et, si sa licence l'exige, à l'attribution de l'onglet « À propos » et de `LICENCES.md`.

### Cartes et couleurs

- **Les échelles de couleurs sont centrées sur la valeur de Paris, pas sur 0.** Sur la carte « Paris par arrondissement », l'échelle divergente rouge-jaune-vert (`d3.interpolateRdYlGn`) place le jaune sur la valeur de Paris entier, ou sur la moyenne par arrondissement pour un nombre absolu (`abs`), et sur l'évolution de Paris en vue « évolution ».
- Rouge = valeur la moins favorable, vert = la plus favorable ; l'ordre s'inverse avec `inv`.
- La taille de la carte de Paris reste la même quel que soit l'indicateur (marge haute réservée au plus grand cartouche).
- Le titre et la phrase d'explication de chaque carte sont dans le cartouche en haut à gauche ; la légende est sous le choix de l'indicateur.
- Paris Centre (1er-4e) est publié d'un seul tenant dans les annexes budgétaires depuis 2020.

### Accessibilité et affichage

- Thème clair et sombre : n'utiliser que les variables CSS (`--ink`, `--muted`, `--accent`, `--s1`…), jamais une couleur en dur pour le texte ou les fonds.
- Graphiques SVG avec `role="img"` et `aria-label`.
- Sous 600 px de large, la carte masque par défaut les noms et les effectifs et réduit la légende.

## 5. Publier une modification

1. Modifier `index.html` sur une branche, vérifier la page dans un navigateur (thème clair et sombre, largeur téléphone).
2. Faire valider la modification par Jérôme avant toute publication sur `main` : **on ne pousse sur `main` que ce qui a été approuvé.**
3. Committer la modification (message en français, préfixé par l'onglet concerné, par exemple « Paris par arrondissement : … »).
4. Régénérer la version hors ligne (section 6) dans **un commit séparé** intitulé `Version statique réf. <sha court du commit précédent>`.
5. Pousser sur `main` : GitHub Pages republie le site en une à deux minutes.

## 5 bis. Régénérer le tableur Excel

`telechargement/donnees-carte-sectorisation-14e.xlsx` rassemble toutes les données de `DATA`, un onglet par jeu de données. Il se régénère à chaque modification des données, avec `python3 outils/export_excel.py` (lit `index.html`, écrit le classeur ; nécessite `openpyxl`). Le lien figure dans l'encart de l'en-tête (`#hdrXlsx`) et en tête des sources de l'onglet « Méthode et sources ».

## 6. Régénérer la version hors ligne

`telechargement/carte-sectorisation-14e-statique.html` est une copie de `index.html` qui fonctionne sans connexion. Elle se régénère **à chaque publication sur `main`**. Il n'existe pas de script dans le dépôt : la transformation se fait à partir d'`index.html`, avec les différences suivantes.

| Élément | Version en ligne | Version hors ligne |
|---|---|---|
| `<title>` | `Sectorisation 14e — carte des mouvements` | suffixe ` (version statique)` |
| d3 | `<script src>` cdnjs | bibliothèque d3 7.9.0 intégrée dans la page |
| En-tête | encart `#hdrDl` « Version hors ligne » avec bouton Télécharger | supprimé, remplacé par la ligne « Version statique du <date> (réf. <sha>) · fonctionne sans connexion » |
| À propos | contact par les tickets GitHub ; bloc `#horsligne` | contact par le texte à transmettre au collectif ; bloc `#horsligne` supprimé ; paragraphe « Version statique du <date> (réf. <sha>) » renvoyant au site en ligne |
| Signaler une erreur | bouton « Ouvrir le ticket sur GitHub » et « Copier le texte » | seulement « Copier le texte », à transmettre au collectif (par exemple sur le groupe WhatsApp du secteur) ; le texte produit par `sigBody()` mentionne la version statique |
| Pied de page | | mention de la version statique |

La mention « Version statique du <date> (réf. <sha>) » apparaît à environ cinq endroits. **À chaque régénération, mettre à jour la date et la référence partout**, y compris :

- dans le texte produit par `sigBody()` de la version hors ligne ;
- dans `index.html`, la date et la taille affichées dans l'encart de l'en-tête (`#hdrDl`, « du 18 novembre 2026, environ 1,3 Mo ») et dans le bloc `#horsligne` de l'onglet À propos.

La référence est le sha court du commit d'`index.html` dont la version hors ligne est tirée. Pour contrôler le résultat :

```sh
grep -o 'Version statique du[^<]\{0,40\}' telechargement/carte-sectorisation-14e-statique.html | sort | uniq -c
```

Toutes les lignes doivent porter la même date et la même référence. Ouvrir ensuite le fichier sans connexion (mode avion) pour vérifier que la carte s'affiche.

## 7. Signalements

Le formulaire « Signaler une erreur » ouvre un ticket prérempli (modèle `.github/ISSUE_TEMPLATE/signalement.yml`) avec l'étiquette `signalement`, plus `chiffre` ou `secteur` selon le type d'erreur. Depuis la fiche d'un îlot, le bouton de signalement préremplit l'îlot, son école actuelle et son école 2027. Les tickets sont publics : ne jamais y laisser de nom d'enfant, d'adresse personnelle ou de numéro de téléphone. Une fois la correction publiée, fermer le ticket avec la mention « corrigé ».

## 8. Points connus à surveiller

- La section « Limites » de l'onglet « Méthode et sources » renvoie à « l'onglet Flux », qui a été fondu dans l'onglet « Fact checking ».
- Les données « Investissement localisé » viennent d'une extraction des PDF des comptes administratifs (seules les « principales opérations » y sont détaillées).
