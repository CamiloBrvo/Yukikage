![Menu d'accueil de Yukikage : le pavillon du lac sous la neige, au crépuscule](docs/cover.jpg)

# Yukikage 雪影

**Un jeu 3D d'exploration et de sabre dans le Japon féodal : tu es un samouraï vagabond, dans une vallée enneigée.**

Promène-toi dans le village, grimpe sur les toits, pousse la porte des maisons, traverse le lac jusqu'à son pavillon. Le katana reste à la ceinture jusqu'à ce que tu en aies besoin. *Yukikage* veut dire « l'ombre des neiges ».

> Le jeu est jouable et encore en développement.

| | |
|---|---|
| ![Le samouraï sur la place, face au grand torii et au lac](docs/rive.jpg) | ![La rue du village un soir de neige, les lanternes allumées](docs/rue.jpg) |
| ![Le pont rouge et le pavillon au milieu du lac](docs/lac.jpg) | ![Le jardin des carpes et la maison de thé](docs/jardin.jpg) |
| ![Le grand escalier de la pagode à la tombée de la nuit](docs/pagode.jpg) | ![Le lac vu depuis le faîte d'un toit](docs/toits.jpg) |

## Le jeu

- **Une vallée à explorer** : village et sa grande rue, lac et pavillon, pagode, jardin des carpes, forêt de cèdres, bambouseraie, sentier des torii et camp de bandits
- **Grimper partout** : murs, avant-toits, pagode et rochers, avec saut de toit en toit et réception dans le foin
- **Le katana à la ceinture** : dégainer, enchaîner trois coups, frapper fort, parer, esquiver, puis rengainer
- **Des bandits** qui patrouillent, entendent, appellent les leurs et encerclent. On peut aussi les surprendre par-derrière ou depuis un toit
- **Des maisons à visiter**, avec leur foyer, leurs lampes et le son étouffé du dehors
- **Des habitants et des animaux** : villageois à qui parler, chats à caresser, carpes, corbeaux et moineaux
- **Des gestes simples** : s'asseoir, boire au puits, prier, sonner la cloche, allumer les lanternes
- **Le jour et la nuit** se suivent, et la neige tombe par moments, pas tout le temps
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
| Clic gauche / `F` | Attaque légère / attaque lourde |
| Clic droit | Se mettre en garde, parer |
| `Tab` | Verrouiller un ennemi |
| `E` | Interagir (maintenir pour laisser passer les heures, assis) |
| `H` | Mettre ou enlever le chapeau |
| `M` | Carte |
| `Échap` | Pause |

L'heure et la météo se changent dans les réglages.

## Performances

La qualité s'adapte à l'ordinateur et baisse si le jeu ralentit. Trois niveaux (basse, moyenne, haute) se choisissent aussi dans les réglages. Il faut un navigateur avec WebGL 2.

## Les objets 3D

![Les objets du village : portique, étal, puits, lanternes, charrette, barque](assets/apercus/props.jpg)

Le dossier [`assets/`](assets) contient tous les modèles en fichiers Blender, prêts à ouvrir et à modifier : maisons, monuments, objets, arbres, plantes, rochers, samouraï, bandits et habitants. Chaque fichier range ses objets côte à côte, avec leurs textures. Les versions allégées et les volumes de collision sont dans des collections masquées.

| | |
|---|---|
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
| `src/life/` | Habitants, chats, oiseaux et carpes |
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
