// What the people of Yukimori say. Keys: day, night, snow, inside, first (once, at the first meeting), fire (somebody put out their fire).
export const PEOPLE = [
  { label: 'Genzo, marchand', first: ['Un voyageur, par ce temps\u00a0? Entrez dans Yukimori, la neige ne mord que les gens pressés.'],
    day: ['Mon étal est presque vide. Les bandits du nord-ouest prennent leur part avant l’hiver.', 'On dit que du pavillon, au milieu du lac, on entend respirer la montagne.', 'Suivez les lanternes rouges. Elles connaissent mieux le chemin que moi.', 'Un bon toit vaut une bonne route. Les corbeaux l’ont compris bien avant nous.'],
    snow: ['Il neige depuis ce matin. Mes pas ont déjà oublié d’où je viens.'], night: ['Je ferme. La nuit n’achète rien, elle emprunte seulement.'], inside: ['Le thé est encore chaud. Asseyez-vous, la porte ne juge personne.', 'Quand le feu parle, je me tais. C’est lui qui a le plus voyagé.'] },
  { label: 'Oume', first: ['Approchez vos mains. Le feu ne demande pas votre nom.'],
    day: ['Mon frère a suivi le sentier du nord-ouest. Là-bas, la fumée n’est jamais celle d’un repas.', 'Quand le lac se tait, c’est qu’il écoute.', 'Le chat au pelage de trois couleurs vient ici chaque matin. Il ne reste jamais pour le remercier.'],
    snow: ['La neige tombe, le feu monte. Entre les deux, il y a nous.'], night: ['La nuit est longue, mais le bois est sec.', 'Regardez vers le lac. La lumière du pavillon ne s’éteint jamais tout à fait.'], inside: ['Écoutez le vent. Cette nuit, il cherche une maison.'], fire: ['Oh… La flamme dormait déjà. Laissez, je vais la réveiller.', 'Le froid n’avait pas besoin de votre aide, étranger.'] },
  { label: 'Le vieux Tahei', first: ['Asseyez-vous si vous voulez. Le lac n’est à personne, le banc non plus.'],
    day: ['Quand j’étais jeune, je montais jusqu’au toit de la pagode. De là-haut, on voit même ce qu’on a perdu.', 'Le pont mène au Pavillon du Miroir. Ce qu’on y voit dépend de ce qu’on y apporte.', 'Je compte les canards. Hier, il en manquait un. Aujourd’hui, c’est moi qui ai mal compté.', 'Un sabre au fourreau pèse moins lourd. Vous verrez, avec l’âge.'],
    snow: ['Chaque flocon tombe à sa place. Moi, j’ai mis soixante ans.'], night: ['Encore un peu. Les étoiles n’ont pas fini.'], inside: ['Mes genoux annoncent la neige mieux que les moines.', 'Dormez ici si la route est trop blanche. Les vieux ronflent, mais ils ne volent pas.'] },
  { label: 'Sayo', first: ['Pardon, je balaie. La neige revient toujours, mais le chemin s’en souvient.'],
    day: ['Montez l’escalier jusqu’à la terrasse. La pagode est plus belle vue de ses propres tuiles, paraît-il.', 'Les hommes du chef au masque rouge passent parfois. Alors on ferme les volets et on compte les enfants.', 'Au jardin des carpes, l’eau ne gèle pas. Les poissons rêvent à notre place.'],
    snow: ['Je balaie, elle tombe. Nous avons fini par bien nous entendre.'], night: ['Les lanternes sont allumées. Vous pouvez être fatigué, maintenant.'], inside: ['Chut… Le petit vient de s’endormir.', 'Il reste du riz. Il reste toujours du riz pour celui qui frappe doucement.'] },
  { label: 'Kiku', first: ['Vous venez du lac\u00a0? Vos sandales ont encore son odeur.'],
    day: ['Les kakis de la ferme sont mûrs sous la neige. Les derniers sont les plus doux.', 'Les torii montent à travers les bambous. Comptez-les, vous n’aurez jamais deux fois le même nombre.', 'Un bandit a perdu son couteau dans la bambouseraie. Personne n’est allé le lui rendre.', 'Si vous grimpez sur les toits, marchez doucement. Ma grand-mère croit que ce sont les renards.'],
    snow: ['Quand il neige ainsi, même les bandits parlent à voix basse.'], night: ['Rentrez avant que la brume ne prenne le chemin.'], inside: ['Le vent peut frapper. On n’ouvre qu’à ceux qui ont des pas.'] },
  { label: 'Frère Ekai', first: ['Je balaie la terrasse. C’est ma façon de monter plus haut.'],
    day: ['Le toit de la pagode a cinq étages et un seul silence. Il est tout en haut.', 'Sonnez la cloche si votre cœur est lourd. Elle porte bien.', 'Au nord-ouest, des hommes ont choisi la faim des autres. Le sabre n’est pas la seule réponse, mais il faut une réponse.'],
    snow: ['La montagne se tait en blanc.'], night: ['La lune balaie mieux que moi.'], inside: ['Restez près de la lampe. Elle suffit.'] },
  { label: 'Le moine Ryoan', first: ['…Ah. Je vous avais pris pour une prière exaucée.'],
    day: ['Dans le pavillon du lac, l’eau vous rendra votre visage. Regardez-le sans dureté.', 'J’ai demandé à la montagne de vous laisser passer. Elle n’a pas dit non.', 'L’Autel des Cimes est plus haut que nos mots. Allez-y le matin.'],
    snow: ['Je prie sous la neige. Elle m’écoute mieux que le soleil.'], night: ['La nuit aussi a besoin qu’on veille sur elle.'], inside: ['Le silence est assez grand pour deux.'] } ];

/** lines of one person, without repeats until all have been said */
export class Voice {
  constructor(i) { this.p = PEOPLE[i % PEOPLE.length]; this.met = false; this.bag = {}; }
  draw(k) { const all = this.p[k] ?? this.p.day; let b = this.bag[k]; if (!b?.length) { b = this.bag[k] = all.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [b[i], b[j]] = [b[j], b[i]]; } if (b.length > 1 && b.at(-1) === this.last) b.reverse(); } return this.last = b.pop(); }
  next({ night, snow, inside }) { if (!this.met) { this.met = true; if (!inside) return this.last = this.p.first[0]; } if (inside) return this.draw('inside'); if (night && Math.random() < .5) return this.draw('night'); if (snow && Math.random() < .3) return this.draw('snow'); return this.draw('day'); }
}
