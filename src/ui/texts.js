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
let bag = {}; /** a line at random, never twice the same in a row */
export function pick(name, list) { let i; do i = Math.floor(Math.random() * list.length); while (list.length > 1 && i === bag[name]); bag[name] = i; return list[i]; }
