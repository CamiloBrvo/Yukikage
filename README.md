![Menu d'accueil de Yukikage : le pavillon du lac sous la neige, au crépuscule](docs/cover.jpg)

# Yukikage 雪影

**Un jeu 3D d'exploration et de sabre dans le Japon féodal : tu es un samouraï vagabond, dans une vallée enneigée.**

Promène-toi dans le village, grimpe sur les toits, pousse la porte des maisons, traverse le lac jusqu'à son pavillon. Le katana reste à la ceinture jusqu'à ce que tu en aies besoin. *Yukikage* veut dire « l'ombre des neiges ».

> Le jeu est jouable et encore en développement.

| | |
|---|---|
| ![Le samouraï sur la place, face au grand torii et au volcan](docs/rive.jpg) | ![La rue du village un soir de neige, les lanternes allumées](docs/rue.jpg) |
| ![Le lac, le pont rouge et le pavillon au matin](docs/lac.jpg) | ![Le jardin des carpes et la maison de thé](docs/jardin.jpg) |
| ![Le grand escalier de la pagode au crépuscule](docs/pagode.jpg) | ![Les sources chaudes et leur vapeur au pied de la falaise](docs/onsen.jpg) |
| ![Le hameau aux toits de chaume, un soir de neige](docs/hameau.jpg) | ![La porte du dojo](docs/dojo.jpg) |
| ![Un duel au sabre sur la place, à la tombée de la nuit](docs/duel.jpg) | ![L’atelier du sculpteur de masques](docs/maison.jpg) |

## Le jeu

- **Une grande vallée à explorer**, d'environ un kilomètre de côté : village et sa grande rue, lac et pavillon, pagode, château, rizières en terrasses, moulin, forêt de cèdres, bambouseraie, sentier des torii, sources chaudes, grotte et camp de bandits
- **Grimper partout** : murs, avant-toits, pagode et rochers, avec saut de toit en toit et réception dans le foin
- **Le combat au sabre** : trois gardes, enchaînements, coup chargé, parade et déviation, riposte, coup de pied, neige aux yeux et iaï. Le katana se range dès que tu n'en as plus besoin
- **Un dojo** avec dix leçons, du premier coup au tir à l'arc, et six duels contre les élèves et leur maître
- **27 maisons à visiter, toutes différentes**, avec leur foyer, leurs lampes et le son étouffé du dehors
- **Une vallée habitée** : familles, enfants, artisans, moines et gardes suivent leur journée, travaillent, mangent et dorment. Chats, chiens, cerfs, singes et oiseaux aussi
- **Des gestes de tous les jours** : pêcher, couper du bois, battre le mochi, ramer, tirer à l'arc, jouer de la flûte, porter une lanterne, faire un bonhomme de neige, ouvrir des coffres, rendre service
- **Le jour, la nuit et le temps qu'il fait** : ciel clair, brume, neige, blizzard et averses, chacun à son tour
- **Une carte dessinée** où l'on se repère et où l'on pose ses marques
- **Musique et ambiances originales**, dehors comme dans les maisons

## Jouer

Il faut [Node.js](https://nodejs.org) 22 ou plus récent, un ordinateur avec clavier et souris (ou une manette), et un navigateur récent.

**Sur Mac**, double-clique sur `Jouer à Yukikage.command`. Le premier lancement installe et construit le jeu.

**Sur tous les systèmes :**

```bash
git clone https://github.com/CamiloBrvo/Yukikage.git
cd Yukikage
npm install
npm run build
npm run preview
```

Ouvre ensuite http://localhost:5195.

## Commandes

| Touche | Action |
|---|---|
| `Z` `Q` `S` `D` / `W` `A` `S` `D` | Se déplacer |
| Souris, molette | Regarder, rapprocher la caméra |
| `Maj` | Courir plus vite |
| `Espace` | Sauter, s'accrocher |
| Avancer contre un mur | Grimper |
| `C` | Rouler, lâcher prise |
| `R` | Dégainer, rengainer |
| Clic gauche | Frapper ; maintenir, sabre au fourreau : iaï |
| `F` | Coup puissant ; maintenir pour le charger |
| Clic droit | Se mettre en garde ; dévier au dernier moment |
| `A` (`Q` sur un clavier QWERTY) | Coup de pied, pour ouvrir une garde |
| `X` | Changer de garde |
| `G` | Jeter de la neige aux yeux |
| `Tab` | Verrouiller un ennemi |
| `E` | Interagir (maintenir pour laisser passer les heures, assis) |
| `H` | Mettre ou enlever le chapeau |
| `M` / `V` | Carte / déplier la mini-carte |
| `Échap` | Pause |

L'heure et la météo se changent dans les réglages.

## Performances

Le jeu vise 60 images par seconde : la finesse de l'image s'adapte à l'ordinateur et baisse un peu si le jeu ralentit. Trois niveaux (basse, moyenne, haute) se choisissent aussi dans les réglages. Il faut un navigateur avec WebGL 2.

## Les objets 3D

![Les objets du village : portique, étal, puits, lanternes, charrette, barque](assets/apercus/props.jpg)

Le dossier [`assets/`](assets) contient tous les modèles en fichiers Blender, prêts à ouvrir et à modifier : maisons et leurs intérieurs, dojo, monuments, objets, arbres, plantes, rochers, armes, animaux, samouraï, bandits et habitants, avec leurs animations. Chaque fichier range ses objets côte à côte, avec leurs textures. Les versions allégées et les volumes de collision sont dans des collections masquées.

| | |
|---|---|
| ![Le dojo, sa porte et son abri](assets/apercus/dojo.jpg) | ![Des intérieurs de maisons](assets/apercus/interiors_a.jpg) |
| ![Les six maisons du village](assets/apercus/houses.jpg) | ![Pagode, temple, porte, pavillon, torii et ponts](assets/apercus/landmarks.jpg) |
| ![Cèdres, pins, érable, prunier et bambous](assets/apercus/trees.jpg) | ![Falaises et rochers enneigés](assets/apercus/rocks.jpg) |

## Sous le capot

Le jeu tourne dans le navigateur avec [Three.js](https://threejs.org) et des shaders GLSL. Une partie des matières (bois, pierre, chaume, neige…) vient de scans libres de [Poly Haven](https://polyhaven.com) (CC0), listés dans [docs/CREDITS.md](docs/CREDITS.md). Les modèles, les autres textures et les sons sont originaux : les modèles et les textures sont générés par des scripts Python dans Blender, la musique et les bruitages par des scripts JavaScript.

| Dossier | Contenu |
|---|---|
| `assets/` | Fichiers `.blend` de tous les objets, et leurs aperçus |
| `blender/` | Scripts de modélisation, d'animation et du relief |
| `public/` | Modèles, textures, sons et niveau exportés pour le jeu |
| `src/core/` | Chargement du monde, collisions, commandes et qualité |
| `src/render/` | Ciel, lumières, neige, eau, matériaux et effets |
| `src/player/`, `src/combat/` | Déplacements, escalade, caméra, animation et combats |
| `src/life/` | Habitants et animaux, et leur vie quotidienne |
| `src/play/`, `src/dojo/` | Activités, objets à porter, leçons et duels |
| `src/ui/`, `src/audio/` | Interface, interactions, carte et son |
| `tools/` | Tests, captures et mesure des performances |

### Développement

| Commande | Effet |
|---|---|
| `npm run dev` | Serveur de développement sur http://localhost:5190 |
| `npm run assets` | Régénère les modèles et textures (Blender 5.3 requis) |
| `npm run assets:blend` | Régénère les fichiers de `assets/` (commande `blender` requise) |
| `npm run check` | Vérifie les modèles exportés |
| `npm test` | Teste marche, escalade, chutes, nage et portes (serveur de développement lancé, Chrome requis) |
| `npm run test:combat` | Joue des combats automatiquement |
| `npm run test:audio` | Vérifie le son |
