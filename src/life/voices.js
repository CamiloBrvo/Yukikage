// What the people of the valley say: the seven first villagers (PEOPLE), the households (lines of households.js), those from elsewhere (OTHERS), and rumours that lead to places. Keys: day, night, snow, inside, first (once, at the first meeting), fire (somebody put out their fire).
export const PEOPLE = [
  { id: 'genzo', first: ['Un voyageur, par ce temps\u00a0? Entrez dans Yukimori, la neige ne mord que les gens pressés.'],
    day: ['Mon étal est presque vide. Les bandits du nord-ouest prennent leur part avant l’hiver.', 'On dit que du pavillon, au milieu du lac, on entend respirer la montagne.', 'Suivez les lanternes rouges. Elles connaissent mieux le chemin que moi.', 'Un bon toit vaut une bonne route. Les corbeaux l’ont compris bien avant nous.'],
    snow: ['Il neige depuis ce matin. Mes pas ont déjà oublié d’où je viens.'], night: ['Je ferme. La nuit n’achète rien, elle emprunte seulement.'], inside: ['Le thé est encore chaud. Asseyez-vous, la porte ne juge personne.', 'Quand le feu parle, je me tais. C’est lui qui a le plus voyagé.'] },
  { id: 'oume', first: ['Approchez vos mains. Le feu ne demande pas votre nom.'],
    day: ['Mon frère a suivi le sentier du nord-ouest. Là-bas, la fumée n’est jamais celle d’un repas.', 'Quand le lac se tait, c’est qu’il écoute.', 'Le chat au pelage de trois couleurs vient ici chaque matin. Il ne reste jamais pour le remercier.'],
    snow: ['La neige tombe, le feu monte. Entre les deux, il y a nous.'], night: ['La nuit est longue, mais le bois est sec.', 'Regardez vers le lac. La lumière du pavillon ne s’éteint jamais tout à fait.'], inside: ['Écoutez le vent. Cette nuit, il cherche une maison.'], fire: ['Oh… La flamme dormait déjà. Laissez, je vais la réveiller.', 'Le froid n’avait pas besoin de votre aide, étranger.'] },
  { id: 'tahei', first: ['Asseyez-vous si vous voulez. Le lac n’est à personne, le banc non plus.'],
    day: ['Quand j’étais jeune, je montais jusqu’au toit de la pagode. De là-haut, on voit même ce qu’on a perdu.', 'Le pont mène au Pavillon du Miroir. Ce qu’on y voit dépend de ce qu’on y apporte.', 'Je compte les canards. Hier, il en manquait un. Aujourd’hui, c’est moi qui ai mal compté.', 'Un sabre au fourreau pèse moins lourd. Vous verrez, avec l’âge.'],
    snow: ['Chaque flocon tombe à sa place. Moi, j’ai mis soixante ans.'], night: ['Encore un peu. Les étoiles n’ont pas fini.'], inside: ['Mes genoux annoncent la neige mieux que les moines.', 'Dormez ici si la route est trop blanche. Les vieux ronflent, mais ils ne volent pas.'] },
  { id: 'sayo', first: ['Pardon, je balaie. La neige revient toujours, mais le chemin s’en souvient.'],
    day: ['Montez l’escalier jusqu’à la terrasse. La pagode est plus belle vue de ses propres tuiles, paraît-il.', 'Les hommes du chef au masque rouge passent parfois. Alors on ferme les volets et on compte les enfants.', 'Au jardin des carpes, l’eau ne gèle pas. Les poissons rêvent à notre place.'],
    snow: ['Je balaie, elle tombe. Nous avons fini par bien nous entendre.'], night: ['Les lanternes sont allumées. Vous pouvez être fatigué, maintenant.'], inside: ['Chut… Le petit vient de s’endormir.', 'Il reste du riz. Il reste toujours du riz pour celui qui frappe doucement.'] },
  { id: 'kiku', first: ['Vous venez du lac\u00a0? Vos sandales ont encore son odeur.'],
    day: ['Les kakis de la ferme sont mûrs sous la neige. Les derniers sont les plus doux.', 'Les torii montent à travers les bambous. Comptez-les, vous n’aurez jamais deux fois le même nombre.', 'Un bandit a perdu son couteau dans la bambouseraie. Personne n’est allé le lui rendre.', 'Si vous grimpez sur les toits, marchez doucement. Ma grand-mère croit que ce sont les renards.'],
    snow: ['Quand il neige ainsi, même les bandits parlent à voix basse.'], night: ['Rentrez avant que la brume ne prenne le chemin.'], inside: ['Le vent peut frapper. On n’ouvre qu’à ceux qui ont des pas.'] },
  { id: 'ekai', first: ['Je balaie la terrasse. C’est ma façon de monter plus haut.'],
    day: ['Le toit de la pagode a cinq étages et un seul silence. Il est tout en haut.', 'Sonnez la cloche si votre cœur est lourd. Elle porte bien.', 'Au nord-ouest, des hommes ont choisi la faim des autres. Le sabre n’est pas la seule réponse, mais il faut une réponse.'],
    snow: ['La montagne se tait en blanc.'], night: ['La lune balaie mieux que moi.'], inside: ['Restez près de la lampe. Elle suffit.'] },
  { id: 'ryoan', first: ['…Ah. Je vous avais pris pour une prière exaucée.'],
    day: ['Dans le pavillon du lac, l’eau vous rendra votre visage. Regardez-le sans dureté.', 'J’ai demandé à la montagne de vous laisser passer. Elle n’a pas dit non.', 'L’Autel des Cimes est plus haut que nos mots. Allez-y le matin.'],
    snow: ['Je prie sous la neige. Elle m’écoute mieux que le soleil.'], night: ['La nuit aussi a besoin qu’on veille sur elle.'], inside: ['Le silence est assez grand pour deux.'] } ];

/** what is told of the places of the map; each one is said by a few people only, once a day at most */
export const RUMOURS = {
  gorge: ['Au nord, derrière le moulin, la chute a gelé debout. On entend l’eau vivre dedans.', 'Suivez la Blanche vers l’amont. Quand il n’y a plus de ciel, vous y êtes.'],
  onsen: ['Les singes ont une source chaude, au nord-est. Ils ne gardent que les serviettes.', 'Mal aux épaules\u00a0? Passez l’Autel des Cimes et suivez la vapeur.'],
  lac_haut: ['Tout en haut, il y a un autre lac. Celui-là, on marche dessus.', 'Du Lac d’en Haut, le volcan paraît assez près pour lui parler.'],
  chateau: ['Le soleil se couche derrière le château de Shirasagi. On dit qu’il y a sa chambre.', 'Au château, la fille du seigneur n’est plus à la fenêtre de l’ouest. Mais la lampe s’allume.'],
  hameau: ['À l’est, après les rizières, les toits touchent terre. C’est Kazahana. On y mange bien.', 'Sept maisons à Kazahana, six fumées. Demandez pour la septième.'],
  grotte: ['Les bateaux de papier descendent tous à la Grotte du Dragon. Les vœux aussi, donc.', 'Au bout du marais, la montagne boit la rivière. Il y a des bougies dedans.'],
  belvedere: ['Du Belvédère des Trois Vents, on voit toute la vallée. Même soi, un peu.', 'Un vieux peintre monte au belvédère chaque matin. Il n’a encore rien peint.'],
  renard: ['Derrière la pagode, après les tombes, quatorze petits torii. Laissez quelque chose au renard.', 'Le renard blanc existe. Il est toujours un peu plus haut que vous.'],
  cimetiere: ['Au Cimetière des Cèdres, une tombe n’a pas de nom. Elle a du riz frais, pourtant.', 'N’allez pas aux cèdres la nuit. Il y vient des gens avec des pelles.'],
  tour: ['La Tour des Corbeaux fume de nouveau. Ce n’est pas une bonne fumée.', 'L’huile du signal est restée dans la tour brûlée. Il ne manque qu’une main.'],
  marais: ['Les grues dansent au marais, juste après l’aube. N’applaudissez pas.', 'La passerelle du marais a perdu trois planches. Moi, c’étaient des dents.'],
  col: ['La Barrière du Col est fermée. La route aussi, d’ailleurs, elle est sous la neige.', 'Au col, il y a un avis de recherche. Un chapeau comme le vôtre, tenez.'],
  charbon: ['Les charbonniers paient un sac sur trois aux bandits. Ils comptent sur leur porte.'], dojo: ['Au Dojo de la Grue, on tombe beaucoup. C’est la première leçon.'] };
/** short lines by trade for those who have no page in the households */
export const OTHERS = {
  saku: { chat: ['Deux seaux, dix voyages. Le puits ne se vide pas, moi si.', 'Ne me faites pas rire, j’en renverse.'] }, hiko: { chat: ['Aiguilles, peignes, almanachs\u00a0! Et des nouvelles, gratuites.', 'J’ai fait le tour de la vallée. Elle est ronde, comme mes dettes.', 'Un parapluie\u00a0? Non, ça, c’est Kasuke. Il mord.'] },
  sen_a: { chat: ['Trois marches, une prière. Il y a beaucoup de marches.', 'Je marche pour un ami. Il aimait mieux dormir.'] }, sen_b: { chat: ['Lui prie, moi je connais le chemin.', 'On ne demande rien. On remercie, pour changer.'] },
  bois_a: { chat: ['Du charbon de chêne. Il tient toute une nuit de dispute.', 'Le Bois Noir est long, avec ça sur le dos.'] }, bois_b: { chat: ['Mon frère porte, moi je coupe. On s’envie.', 'Reculez un peu. Le bois saute.'] }, goro: { chat: ['Le four respire. S’il tousse, je me lève.', 'Trois jours de feu, un jour de silence.', 'Voyez les marques sur la porte. Ce sont des sacs perdus.'] },
  yohei: { chat: ['Il s’appelle Kuro. Il sait la route, je lui tiens compagnie.', 'Ne le pressez pas. Il a déjà choisi son heure.'] }, hatsu: { chat: ['Chez nous, le toit pèse plus que la maison.', 'Entrez vous chauffer. Baissez la tête, c’est tout ce qu’on demande.'] }, toku: { chat: ['Sous la neige, le riz de l’an prochain dort déjà.', 'Une terrasse par grand-père. J’en ai onze.'] },
  kichi: { chat: ['T’as déjà glissé depuis le toit\u00a0? Moi, deux fois.', 'Chat\u00a0! …Ah non, pas vous.'] }, omoto: { chat: ['Kichi triche. Il court plus vite.', 'Le bœuf, il m’aime bien.'] }, minot: { chat: ['Papa dit que je suis tombé dans la farine. C’est vrai.', 'Le renard a volé ma botte. L’autre, je la garde.'] },
  ronde_a: { chat: ['De la porte au vieux puits, et retour. Ma semelle connaît chaque pierre.'] }, ronde_b: { chat: ['La nuit, le château craque. On finit par lui répondre.'] }, col_a: { chat: ['Personne ne sort. Personne n’entre. On tient la porte d’un mur.', 'Votre chapeau me rappelle quelqu’un. Passez.'] }, col_b: { chat: ['Le vent vient d’ailleurs. C’est le seul qui n’ait pas de papiers.'] },
  denji: { chat: ['Douze jours que j’attends la route. Ma marchandise était fraîche.', 'Vous n’achèteriez pas du poisson\u00a0? Non. Personne.'] }, glace: { chat: ['Chut. Il réfléchit, là-dessous.', 'La glace parle avant de céder. Écoutez-la.'] }, bain_a: { chat: ['Ah… Un singe m’a pris ma place. Je n’ai pas discuté.', 'Fermez la porte. Ah, c’est vrai, il n’y en a pas.'] }, bain_b: { chat: ['On voit les gens, au bain. Les titres restent au clou.'] },
  veuve: { chat: ['Je lui raconte le village. Il était curieux.', 'Le riz de la tombe sans nom\u00a0? Ce n’est pas moi. J’aurais aimé.'] }, peintre: { chat: ['J’attends que la montagne se tienne tranquille.', 'Le blanc, c’est ce qu’on laisse. Regardez tout ce qu’on m’a laissé.'] }, ermite: { chat: ['Un.', 'Vous êtes le deuxième, cet hiver. Le premier, c’était moi.', 'Écoutez l’eau s’en aller. Elle ne se retourne pas.'] }, roseau: { chat: ['Les roseaux de cette année feront le toit de l’an prochain.', 'Parlez bas. Les grues n’aiment pas les voix d’hommes.'] } };
const SNOW = ['Il neige. Prenez garde aux avant-toits.', 'La neige efface tout. Pas les dettes.', 'Vous voilà blanc comme un héron.'], NIGHT = ['Il est tard. Suivez les lanternes.', 'La nuit, on parle bas\u00a0: les murs sont en papier.', 'Bonne nuit, voyageur.'];
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
/** two people who meet: what one may overhear */
export const PAIRS = [['Votre dos\u00a0?', 'Il annonce la neige. Il a toujours raison.'], ['On a revu la fumée, au camp.', 'Rentrez vos sacs. Et vos filles.'], ['Il paraît que Naoki pleure encore.', 'C’est le saké. Ou Kiku. Ou les deux.'], ['Le rōnin a salué ma mère.', 'Alors c’est un homme bien.'], ['Quelqu’un marche sur les toits.', 'Haru dit que c’est un renard.'], ['La soupe de Bunta\u00a0?', 'Trop salée. J’en ai repris.']];

/** the voice of one person: first meeting, his own lines, weather, night, now and then a rumour. No line comes back before all have been said */
export class Voice {
  constructor(d, home, common, i) {
    const old = PEOPLE.find(p => p.id === d.id), own = k => (home?.lines?.[k] ?? []).filter(l => l[0] === d.id).map(l => l[1]), kid = d.age < 14; this.kid = kid; this.met = false; this.bags = {}; this.n = i % 2; this.common = common;
    this.sets = { first: old?.first ?? own('greet'), chat: [...own('chat'), ...(old?.day ?? []), ...(OTHERS[d.id]?.chat ?? [])], night: old?.night ?? (kid ? [] : NIGHT), snow: old?.snow ?? (kid ? [] : SNOW), inside: [...own('greet'), ...(old?.inside ?? [])], react: own('react'), fire: old?.fire ?? [] };
    if (!this.sets.chat.length) this.sets.chat = own('greet'); if (!this.sets.chat.length) this.sets.chat = kid ? common.child_chat : common.adult_greet; if (!this.sets.react.length) this.sets.react = kid ? common.child_react : common.adult_react; const keys = Object.keys(RUMOURS); this.sets.rumour = kid || d.guard ? [] : [0, 5].map(k => keys[(i * 3 + k) % keys.length]).map(k => RUMOURS[k][(i >> 1) % RUMOURS[k].length]);
  }
  draw(k) { const all = this.sets[k]; if (!all?.length) return null; let b = this.bags[k]; if (!b?.length) { b = this.bags[k] = shuffle(all.slice()); if (b.length > 1 && b.at(-1) === this.last) b.reverse(); } return this.last = b.pop(); }
  /** a line of everybody: guard_warn, night_intruder, sheathed ... */
  any(k) { const l = this.common[k]; return l[Math.random() * l.length | 0]; }
  next({ night, snow, inside }) {
    if (!this.met) { this.met = true; const f = this.draw('first'); if (f) return f; } this.n++; if (this.n % 3 === 2) { const r = this.draw('rumour'); if (r) return r; } if (inside && Math.random() < .35) { const l = this.draw('inside'); if (l) return l; }
    if (night && Math.random() < .35) { const l = this.draw('night'); if (l) return l; } if (snow && Math.random() < .25) { const l = this.draw('snow'); if (l) return l; } return this.draw('chat') ?? this.any('adult_greet');
  }
}
