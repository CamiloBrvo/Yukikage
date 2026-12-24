// Everything the world says in writing. Non-breaking spaces before : ; ! ? and typographic apostrophes.
export const WEATHER = { clear: 'Ciel clair', cloudy: 'Ciel couvert', mist: 'Brume', snow: 'Neige', blizzard: 'Blizzard' };
export const hour = h => { const m = Math.floor(h * 60 + .01) % 1440; return `${Math.floor(m / 60)}\u00a0h\u00a0${String(m % 60).padStart(2, '0')}`; };
/** signposts, by the nearest region: title, the line carved underneath */
export const SIGNS = {
  rive: 'Qui traverse le pont en silence entend le lac respirer.', village: 'Ici, chaque porte s’ouvre au voyageur transi.', pagode: 'Encore quelques marches, et le vent.', ferme: 'Prenez un kaki. Laissez le plus beau aux oiseaux.', bambous: 'Le bambou plie sous la neige, puis se relève.',
  sanctuaire: 'L’eau du puits ne gèle jamais.', torii: 'Saluez avant la première porte.', camp: 'Passé cette borne, gardez la main sur le sabre.', jardin: 'Les carpes dorment. Marchez doucement.', dojo: 'On entre avec sa colère. On ressort sans elle.', lac: 'L’eau est plus froide qu’elle n’en a l’air.', pavillon: 'Le miroir ne garde aucun visage.', cimes: 'Plus haut, il n’y a que le ciel.',
};
export const JIZO = ['Quelqu’un lui a noué un bonnet rouge. La neige s’y est posée quand même.', 'Le petit gardien sourit, les yeux clos.', 'Vous chassez la neige de ses épaules.', 'Il veille sur ceux qui marchent seuls.', 'À ses pieds, trois cailloux et une châtaigne.', 'Le vent se tait un instant.'];
export const PRAY = ['Vous ne demandez rien. C’est déjà beaucoup.', 'Le bruit de vos mains se perd dans les cèdres.', 'Que la route soit longue, et les nuits, claires.', 'La neige continue de tomber. C’est une réponse.'];
export const WELL = ['L’eau est si froide qu’elle a un goût d’étoile.', 'Au fond du puits, un rond de ciel.', 'Vous buvez. Le souffle revient.'];
export const TEA = ['Le thé fume. Dehors, il peut bien neiger.', 'Amertume d’abord, douceur ensuite.', 'La tasse réchauffe les mains avant le cœur.', 'Vous écoutez l’eau frémir dans la bouilloire.'];
export const BELL = ['Le son descend jusqu’au lac, et le lac le garde.', 'La montagne répond, longtemps après.', 'Dans la vallée, quelqu’un a levé la tête.'];
/** gestures taught during the first minutes: [id, actions, text] */
export const HINTS = [['move', ['move'], 'Marcher'], ['sprint', ['sprint'], 'Maintenir pour courir plus vite'], ['climb', ['jump'], 'Face à un mur, sauter pour grimper'], ['draw', ['draw'], 'Dégainer le sabre, puis le rengainer'], ['map', ['map'], 'Déplier la carte']];
// ------------------------------------------------------------------ the acts of src/play
export const FISH = {
  fish_a: ['Un iwana. La tache blanche brille encore.', 'Un iwana, froid comme une lame.', 'La rivière vous le prête.'], fish_b: ['Une carpe. Elle vous regarde sans rancune.', 'Une vieille carpe, large comme un livre.'], fish_c: ['Un wakasagi. À peine un éclat.', 'Un petit wakasagi, presque transparent.'],
  boot_old_a: ['Une sandale de paille. Quelqu’un est rentré à cloche-pied.', 'Une vieille botte. L’eau l’a gardée longtemps.'], bottle_a: ['Une bouteille.'], lost: ['La ligne casse. L’eau se referme.', 'Il est reparti. Il en parlera aux autres.', 'Trop tendue. Le fil a chanté, puis plus rien.'],
};
export const BOTTLE = 'Une bouteille cachetée. Il y a un papier dedans.';
export const DREAMS = ['Vous rêvez d’une porte ouverte sur la neige.', 'Vous rêvez que vos pas vous précèdent.', 'Dans le rêve, le sabre est un poisson. Il s’en va.', 'Quelqu’un chante dans une maison que vous ne trouvez pas.', 'Vous rêvez d’un été, d’une cigale, d’une main dans vos cheveux.', 'La montagne vous demande votre nom. Vous l’avez oublié.', 'Un chat dort sur votre poitrine. Il pèse le poids d’une année.', 'Vous rêvez que le lac est un ciel, et que vous y marchez.', 'Une lanterne descend l’escalier toute seule.', 'Votre maître verse le thé. Il ne dit rien. C’est assez.', 'Vous comptez les flocons. Vous n’en perdez aucun.', 'Vous rêvez que vous dormez, et que quelqu’un veille.'];
export const ORACLES = [
  ['Grande chance', 'Ce que vous avez perdu se tient déjà derrière vous.'], ['Grande chance', 'La porte du bas est ouverte. Celle du haut le sera.'], ['Chance', 'Quelqu’un vous attend et n’ose pas le dire.'], ['Chance', 'Le bain du soir lave plus que la poussière.'], ['Chance', 'Écoutez sous les toits quand le vent se lève.'],
  ['Petite chance', 'La neige viendra. Rentrez du bois.'], ['Petite chance', 'Partagez le repas. Gardez l’arête pour le chat.'], ['Petite chance', 'Un petit pas de côté évite un long détour.'], ['Petite chance', 'Au large, une île se souvient d’un air.'], ['Chance à venir', 'Le bambou coupé repousse. Pas à la même place.'], ['Chance à venir', 'Attendez l’aube avant de répondre.'],
  ['Malchance', 'Le chemin est noir. Portez votre propre feu.'], ['Malchance', 'Ce que vous cherchez vous évite. Asseyez-vous.'], ['Grande malchance', 'Le pire est passé. Personne ne vous l’avait dit.'],
];
export const WISHES = ['Que ma santé tienne bon.', 'Que la route soit douce.', 'Que l’on veille sur elle.'];
/** three stories: the boatman and the pagoda, the smith's daughter, the lost brother of the chief */
export const LETTERS = [
  ['Au passeur', 'Je compte les marches. Il y en a cent huit. Tu n’en as jamais monté une seule.'], ['À celle de la pagode', 'Je rame le soir. Votre lampe est la seule qui ne tremble pas dans l’eau.'], ['Au passeur', 'Alors je la laisserai allumée plus tard.'], ['À celle de la pagode', 'Le lac a gelé sur les bords. Je viendrai à pied.'], ['Au passeur', 'J’ai balayé l’escalier. Pas trop vite.'], ['Sans nom', 'Ils se sont assis sur la dernière marche. Personne n’a rien dit de la soirée.'],
  ['Au maître de forge', 'Père, je sais que tu as trouvé la lame sous le plancher. C’est moi qui l’ai faite.'], ['À ma fille', 'Elle est mal trempée, trop lourde au bout, et je n’ai pas dormi de la nuit. Recommence.'], ['Au maître de forge', 'La deuxième chante. Écoute-la près du puits.'], ['À ma fille', 'J’ai dit au village qu’elle était de moi. J’ai eu honte. J’irai leur dire demain.'], ['Affiché à la forge', 'Les sabres de cette maison sont signés Aki. Le vieux tient le soufflet.'],
  ['À mon frère', 'Tu as pris le col, j’ai pris la vallée. On s’était dit : jusqu’au printemps.'], ['À mon frère', 'Trois printemps. On me dit qu’un homme de ta taille commande au camp.'], ['Sans adresse', 'Je ne redescendrai pas. Ne donne pas mon nom aux petits.'], ['À mon frère', 'Je leur ai dit que tu chassais. J’ai laissé un bol, comme avant.'], ['Au dos d’une carte', 'Le bol était encore chaud.'],
];
export const BOOKS = ['Des noms de vents, rangés par saison.', 'Un traité du thé. Quelqu’un a corrigé dans la marge : « moins ».', 'Des comptes. Beaucoup de riz, peu de sel, une poupée.', 'Un recueil de poèmes. Une aiguille de pin marque la page.'];
export const FOUND = ['Un kimono plié, qui sent le cèdre.', 'Une toupie, et sa ficelle.', 'Des aiguilles, du fil bleu, un ongle de lune.', 'Un kaki séché. Vous le laissez.', 'Rien. Ou alors quelqu’un l’a déjà pris.'];
export const CHIME = ['Il sonnait pour personne. Maintenant, c’est pour vous.', 'Du verre, froid, et une seule note.', 'Vous le tenez par le fil. Il se tait enfin.'];
export const RAIL = ['Le vent trouve la place aussitôt.', 'Une note de plus dans la galerie.', 'Il répond à ses voisins.'];
export const MEAL = { noodles: ['« Mangez pendant que c’est chaud. »', '« Vous avez l’air d’avoir marché. »'], dango: ['« Trois. Le dernier est le meilleur. »'], yakiimo: ['« Attention, c’est brûlant. »'], after: ['Le bol est vide. Le monde, un peu moins froid.', 'La chaleur descend jusqu’aux pieds.'], tea: '« Encore vous ! Un thé, alors. »' };
export const BATH = ['L’eau prend tout le poids.', 'La neige fond avant de vous toucher.', 'Vous ne pensez à rien. Longtemps.'];
export const FLUTE = 'De l’autre rive, une flûte vous rend vos dernières notes.';
/** small services: who = part of the name of the one who asks, or null: the nearest villager */
export const SERVICES = {
  seau: ['Mon seau est vide, et mes genoux aussi.', 'Le puits vous connaît, maintenant.'], planches: ['Trois planches, et la passerelle revit.', 'Elle tient. Passez le premier.'], balayer: ['Les marches, avant la neige du soir.', 'On entend les pas, à présent. Venez boire.'], cerfvolant: ['Mon cerf-volant est là-haut !', 'Regardez ! Il se souvient du vent !'],
  chat: ['Le chat n’est pas rentré. Il suit toujours le poisson.', 'Le voilà. Il fait semblant de rien.'], torii: ['Le sentier des Torii est noir.', 'D’en bas, on dirait un collier. Merci.'], bois: ['Le feu baisse, et la nuit est longue.', 'Ça, c’est du feu. Donnez-moi votre lame, je la réveille.'], bento: ['C’est pour grand-père, à la ferme. Il oublie de manger.', 'Il a tout mangé. Il regardait la route depuis midi.'],
};
let bag = {}; /** a line at random, never twice the same in a row */
export function pick(name, list) { let i; do i = Math.floor(Math.random() * list.length); while (list.length > 1 && i === bag[name]); bag[name] = i; return list[i]; }
