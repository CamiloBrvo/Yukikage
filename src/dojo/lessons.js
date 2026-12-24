// The programme of the dojo: ten lessons made of steps, six duels, and the few words of the master. A step is one instruction, done with the hands; a miss slows the exercise down and the master shows the gesture again.
//
// lesson: { id, name, note, place (dojo.js PLACES), wood: wooden sword, armed, who (default: the master), last (his word), steps }
// step: { keys, text | text(S), n, vain: said after three blows that count for nothing, say, demo (clip shown), start(S), tick(S, dt), end(S), on: { event: (data, S) => 1 done once | 0 | -1 missed | { n } | [-1, 'why'] } }     S: the session of dojo.js
import { striker, guard, stand } from './partner.js';
import { rand } from '../combat/util.js';
const post = (test, why) => (d, S) => d.post === S.post ? test(d, S) : 0;
const lock = S => { S.P.lockTarget = S.e; }, free = S => { S.P.lockTarget = null; };
const teach = drill => S => { S.e.rise(drill); lock(S); };
const missed = why => () => [-1, why];
const NAME = { mid: 'moyenne', high: 'haute', low: 'basse' };
const slip = d => d.dodged && !d.landed ? 1 : 0;

export const LESSONS = [
  { id: 'cadence', name: 'La cadence', note: 'Le poteau de paille, coups légers.', place: 'straw', armed: true, last: 'Le poteau vous remercie. Il est le seul.', steps: [
    { keys: ['attack'], text: 'Trois coups légers', n: 3, say: 'Frappez le poteau. Il ne se vexe jamais.', demo: 'la1', on: { post: post(d => /^(cut|iai|run|low)/.test(d.id) ? 1 : 0) } },
    { keys: ['attack'], text: 'Cinq coups d’une seule haleine', n: 5, say: 'Maintenant, les cinq. Chacun naît du précédent.', demo: 'la3', start: S => { S.row = 0; }, tick: S => { const H = S.C.hero; if (S.n && S.n < 5 && !H.cut && H.comboT > .75) { S.n = 0; S.miss('Trop de silence entre deux coups.'); } }, on: { post: post((d, S) => { const k = +(/^cut(\d)$/.exec(d.id)?.[1] ?? 0); return k ? { n: k === 1 ? 1 : k === S.n + 1 ? k : k === S.n ? k : 0 } : 0; }) } },
    { keys: ['attack'], text: 'Un coup sur chaque battement', n: 4, say: 'Écoutez le bois. Frappez avec lui, pas contre lui.', start: S => { S.beat = 0; S.k = 0; }, tick: (S, dt) => { const T = .8 / S.slow; S.beat += dt; if (S.beat >= T) { S.beat -= T; S.D.sound('hit_wood', S.e.pos, .9, .62); S.lit = !S.lit; } }, on: { post: post((d, S) => { const T = .8 / S.slow, off = Math.min(S.beat, T - S.beat); return off < .21 ? 1 : [-1, S.beat < T / 2 ? 'Après le bois.' : 'Avant le bois.']; }) } },
    { keys: ['attack'], text: 'Au troisième coup, gardez le bouton enfoncé', n: 1, say: 'La pointe va plus loin que le fil.', demo: 'la4', on: { post: post(d => d.id === 'thrust' ? 1 : d.id === 'cut4' ? [-1, 'Deux coups, puis tenez le troisième.'] : 0) } } ] },

  { id: 'armure', name: 'La frappe lourde', note: 'Le mannequin d’armure et son bras tournant.', place: 'armour', armed: true, last: 'Il est en fer, vous non. Pensez-y.', steps: [
    { keys: ['heavy'], text: 'Tenez, attendez l’éclat, relâchez', n: 2, say: 'Une frappe lourde se mûrit. Puis elle tombe.', demo: 'hv_release', start: S => { S.post.fierce = false; }, on: { post: post(d => d.id === 'heavy0' ? [-1, 'Trop tôt. L’éclat d’abord.'] : /^heavy/.test(d.id) ? 1 : 0) } },
    { keys: ['heavy', 'block'], text: 'Le bras revient : parez-le', n: 3, say: 'Tout ce qu’on pousse revient. Levez la garde à l’éclat.', start: S => { S.post.fierce = true; lock2(S); }, end: S => { S.post.fierce = false; free(S); }, on: { arm: d => /parry|block|slip/.test(d.result) ? 1 : d.result === 'hit' ? [-1, 'Il revient toujours. Attendez-le.'] : 0 } },
    { keys: ['kick', 'attack'], text: 'Du pied, écartez le bras, puis frappez', n: 2, say: 'Une garde se brise rarement. Elle s’ouvre.', demo: 'kick', start: S => { S.t0 = 0; }, on: { opened: (d, S) => { S.t0 = 1; return 0; }, post: post((d, S) => d.id === 'kick' ? 0 : S.post.open > 0 && S.t0 ? (S.t0 = 0, 1) : S.t0 ? (S.t0 = 0, [-1, 'Le bras s’est refermé. Plus vite derrière le pied.']) : 0) } },
    { keys: ['attack', 'attack', 'heavy'], text: 'Deux coups légers, puis le coup puissant', n: 1, say: 'Le troisième monte par-dessous. Aucune garde n’y tient.', demo: 'hv_rise', on: { post: post(d => d.id === 'rise' ? 1 : /^heavy/.test(d.id) ? [-1, 'Deux légers d’abord.'] : 0) } } ] },

  { id: 'garde', name: 'La garde et la parade', note: 'Contre le maître, au sabre de bois.', place: 'hall', wood: true, armed: true, window: 1.55, last: 'Vous regardez la lame. Regardez l’épaule.', steps: [
    { keys: ['block'], text: 'Gardez la garde levée', n: 3, vain: 'Ne frappez pas. Levez la garde.', say: 'Je frappe lentement. Tenez.', start: teach(striker({ ids: ['cut'], gap: 1.5, tempo: .68 })), on: { block: () => 1, parry: () => 1, struck: missed('La garde, avant le coup.') } },
    { keys: ['block'], text: 'Levez la garde à l’éclat, au dernier moment', n: 3, vain: 'Ne frappez pas. Levez la garde.', say: 'Baissez la garde. Ne la levez qu’à l’éclat.', demo: 'deflect_r', start: teach(striker({ ids: ['cut'], gap: 1.6, tempo: .7 })), on: { parry: () => 1, block: missed('Gardée trop tôt. Attendez l’éclat.'), struck: missed('Trop tard. Encore, plus lentement.') } },
    { keys: ['block'], text: 'Une parade parfaite, quoi qu’il vienne', n: 2, vain: 'Ne frappez pas. Levez la garde.', say: 'Je change de coup. L’éclat, lui, ne change pas.', start: teach(striker({ ids: ['cut', 'over', 'back'], gap: 1.5, tempo: .74 })), on: { parry: d => d.perfect ? 1 : 0, block: missed('Plus tard.'), struck: missed('Plus tôt.') } },
    { keys: ['block'], text: 'Il feint : sans éclat, ne bougez pas', n: 3, vain: 'Ne frappez pas. Levez la garde.', say: 'Je vais mentir un peu.', start: teach(striker({ ids: ['cut', 'over'], gap: 1.2, tempo: .76, feint: .55 })), on: { parry: () => 1, block: missed('Vous avez cru au mensonge.'), struck: missed('L’éclat, seulement l’éclat.') } } ] },

  { id: 'esquive', name: 'L’esquive', note: 'S’écarter, puis répondre.', place: 'hall', wood: true, armed: true, last: 'Le meilleur sabre est celui qui passe à côté.', steps: [
    { keys: ['move', 'dodge'], text: 'Écartez-vous quand la lame part', n: 3, vain: 'Ne frappez pas. Écartez-vous.', say: 'Un pas suffit. Deux, c’est de la peur.', demo: 'side_l', start: teach(striker({ ids: ['cut', 'over'], gap: 1.5, tempo: .7 })), on: { over: slip, struck: missed('Un peu plus tôt. De côté.') } },
    { keys: ['dodge'], text: 'Éclat rouge : on ne pare pas, on s’écarte', n: 2, vain: 'Ne frappez pas. Écartez-vous.', say: 'Rouge, la garde ne sert plus à rien.', start: teach(striker({ ids: ['red'], gap: 1.7, tempo: .76 })), on: { over: d => d.red ? slip(d) : 0, struck: missed('Rouge. Écartez-vous.') } },
    { keys: ['dodge', 'attack'], text: 'Esquivez au plus près, puis frappez', n: 2, vain: 'Esquivez d’abord. Frappez ensuite.', say: 'Laissez passer la lame contre vous. Le temps s’ouvre.', demo: 'dodge_counter', start: teach(striker({ ids: ['cut', 'over'], gap: 1.7, tempo: .7 })), on: { touch: d => d.id === 'counter' ? 1 : 0, struck: missed('Plus tôt d’un souffle.') } } ] },

  { id: 'gardes', name: 'Les trois gardes', note: 'Au milieu, haute, basse : à chacun la sienne.', place: 'hall', wood: true, armed: true, last: 'Trois gardes. La quatrième est de ne pas se battre.', steps: [
    { keys: ['stance'], text: 'Passez par les trois gardes', n: 3, say: 'Montrez-moi les trois.', start: S => { S.e.rise(stand); lock(S); }, on: { stance: () => 1 } },
    ...[['bokken', 'mid', 'Contre le sabre : garde moyenne', 'Au sabre, le milieu.'], ['lance', 'low', 'Contre la lance : garde basse', 'La lance est longue. Passez dessous.'], ['masse', 'high', 'Contre la masse : garde haute', 'Lourd contre lourd. Montez.']].map(([w, s, text, say]) => {
      const judge = (d, S) => d.stance !== s ? (S.wrong = S.t, [-1, `Vous êtes en garde ${NAME[d.stance]}. Il faut la garde ${NAME[s]}.`]) : (d.e.unguard?.(.7), 1);
      return { keys: ['stance', 'attack'], text: S => S.C.hero.stance === s ? text : `${text}. Vous : ${NAME[S.C.hero.stance]}`, n: 3, say, start: S => { S.e.arm(w); S.e.rise(guard); lock(S); }, end: S => S.e.arm('bokken'), on: { guarded: judge, touch: judge } }; }) ] },

  { id: 'riposte', name: 'La riposte et l’iaï', note: 'Répondre, dégainer, finir.', place: 'hall', wood: true, armed: true, window: 1.6, last: 'Finir, c’est aussi savoir s’arrêter à un doigt.', steps: [
    { keys: ['block', 'attack'], text: 'Parade parfaite, puis frappez aussitôt', n: 2, vain: 'Parez d’abord. Frappez ensuite.', say: 'Une parade sans réponse est une phrase sans verbe.', demo: 'riposte', start: teach(striker({ ids: ['cut', 'over'], gap: 1.7, tempo: .7 })), on: { touch: d => d.id === 'riposte' ? 1 : 0, struck: missed('Encore. Je ralentis.') } },
    { keys: S => S.P.armed ? ['draw'] : ['attack'], text: S => S.P.armed ? 'Rengainez d’abord' : 'Au fourreau, immobile : tenez, puis relâchez', n: 2, vain: 'Le sabre au fourreau, d’abord.', say: 'Le coup le plus rapide part du fourreau.', demo: 'iai_cut', start: S => { S.e.rise(stand); lock(S); }, on: { touch: d => d.id === 'iaiFull' ? 1 : d.id === 'iai' ? [-1, 'Laissez-le mûrir. L’éclat d’abord.'] : 0 } },
    { keys: S => S.e.broken > 0 ? ['attack'] : ['heavy'], text: S => S.e.broken > 0 ? 'Maintenant : achevez le geste' : 'Frappez fort jusqu’à briser sa garde', n: 1, vain: 'Trop léger. La frappe lourde.', say: 'Brisez ma garde. Puis arrêtez-vous à un doigt.', start: S => { S.e.canCrack = true; S.e.rise(guard); lock(S); }, end: S => { S.e.canCrack = false; }, on: { touch: d => d.id === 'finisher' ? 1 : 0 } } ] },

  { id: 'tameshigiri', name: 'Tameshigiri', note: 'La vraie lame, sur la paille roulée.', place: 'mats', armed: true, last: 'La paille ne ment pas. Regardez la coupe.', steps: [
    { keys: ['attack'], text: 'Tranchez deux nattes', n: 2, say: 'La lame fait le travail. Ne la dérangez pas.', demo: 'la1', start: S => S.D.mats.forEach(m => m.renew()), on: { mat: d => d.cut ? 1 : d.id === 'kick' ? 0 : [-1, 'Elle a plié. Reprenez votre souffle.'] } },
    { keys: ['move', 'attack'], text: 'Les trois nattes, sans vous arrêter', n: 3, say: 'Trois, comme si c’était une.', start: S => { S.D.mats.forEach(m => m.renew()); S.t0 = 0; }, tick: S => { if (S.n && S.n < 3 && S.t - S.t0 > 7 / S.slow) { S.n = 0; S.D.mats.forEach(m => m.renew()); S.miss('Vous réfléchissez. Recommencez.'); } }, on: { mat: (d, S) => { if (!d.cut) return 0; if (!S.n) S.t0 = S.t; return 1; } } },
    { keys: S => S.P.armed ? ['draw'] : ['attack'], text: S => S.P.armed ? 'Rengainez' : 'Du fourreau : tenez, puis relâchez', n: 1, say: 'Une seule, depuis le fourreau.', demo: 'iai_cut', start: S => S.D.mats.forEach(m => m.renew()), on: { mat: (d, S) => { if (d.id === 'iaiFull' && d.cut) return 1; S.D.later(1.6, () => S.D.mats.forEach(m => m.cut && m.renew())); return [-1, 'Du fourreau, et attendez l’éclat.']; } } } ] },

  { id: 'balles', name: 'Les balles de paille', note: 'Shun lance. Il vise bien.', place: 'balls', who: 'shun', wood: true, armed: true, window: 1.8, last: 'Shun s’excuse. Moi, non.', steps: [
    { keys: ['block'], text: 'Détournez les balles', n: 3, say: 'Shun va lancer. Ne le regardez pas, lui.', start: S => { S.next = 1.6; }, tick: toss(2.4), on: { ball: d => /parry|block/.test(d.how) ? 1 : d.how === 'hit' ? [-1, 'De la paille. Ç’aurait pu être une flèche.'] : 0 } },
    { keys: ['attack'], text: 'Frappez-les en vol', n: 3, say: 'Maintenant, coupez-leur la route.', start: S => { S.next = 1.4; }, tick: toss(2.3), on: { ball: d => d.how === 'cut' ? 1 : d.how === 'hit' ? [-1, 'Frappez avant qu’elle n’arrive.'] : 0 } },
    { keys: ['block', 'attack'], text: 'Comme vous voulez, mais toutes', n: 5, say: 'Plus vite, Shun.', start: S => { S.next = 1.2; }, tick: toss(1.35), on: { ball: d => /parry|block|cut|slip/.test(d.how) ? 1 : d.how === 'hit' ? [-1, 'Respirez entre deux.'] : 0 } } ] },

  { id: 'arc', name: 'L’arc', note: 'Dix-neuf mètres, trois cibles de paille.', place: 'range', bow: true, last: 'La flèche était partie avant vos doigts.', steps: [
    { keys: ['attack'], text: 'Tenez pour bander, visez, relâchez', n: 1, say: 'Tenez. Ne lâchez pas la flèche : laissez-la partir.', on: { arrow: (d, S) => d.hit ? 1 : [-1, d.why ?? 'De peu. Encore.'] } },
    { keys: ['attack'], text: 'Trois flèches dans la paille', n: 3, say: 'Encore trois. Respirez avant, pas pendant.', on: { arrow: d => d.hit ? 1 : [-1, d.why ?? 'De peu. Encore.'] } } ] },

  { id: 'calme', name: 'Le sabre au repos', note: 'Dégainer sans hâte, ranger sans bruit.', place: 'quiet', last: 'C’est la leçon la plus longue. Elle ne finit pas.', steps: [
    { keys: ['draw'], text: 'Dégainez', n: 1, say: 'Sans hâte. Personne ne vous attend.', on: { draw: () => 1 } },
    { keys: ['draw'], text: S => S.P.armed ? 'Immobile, rengainez' : 'Dégainez de nouveau', n: 1, say: 'Ne bougez plus. Le sabre rentre de lui-même.', demo: 'noto', on: { noto: d => d.phase === 'click' ? 1 : 0, sheathe: (d, S) => S.moved ? [-1, 'Immobile. Reprenez.'] : 0 }, tick: S => { if (S.P.speed > .5) S.moved = S.t; else if (S.t - (S.moved || 0) > 2) S.moved = 0; } },
    { keys: S => S.P.armed ? ['draw'] : ['attack'], text: S => S.P.armed ? 'Et le calme : rengainez, immobile' : 'Un seul coup, dans le vide', n: 1, say: 'Un coup. Puis plus rien.', start: S => { S.did = false; }, on: { cut: (d, S) => { S.did = true; return 0; }, noto: (d, S) => d.phase === 'click' && S.did ? 1 : 0 } },
    { keys: [], text: 'Restez immobile, trois souffles', n: 3, say: 'Écoutez la neige.', start: S => { S.q = 0; }, tick: (S, dt) => { if (S.P.speed > .3) { if (S.q > .5) S.miss('Vous étiez déjà ailleurs.'); S.q = 0; S.n = 0; } else if ((S.q += dt) > 2.4) { S.q = .01; S.gain(); } }, on: {} } ] },
];
function lock2(S) { S.P.lockTarget = S.post.t; }
function toss(gap) { return (S, dt) => { const e = S.e; if ((S.next -= dt) > 0 || S.rest) return; S.next = gap / S.slow + rand(-.1, .3); e.do('throw', { fade: .12, speed: 1.05, onEvent: n => { if (n === 'release') { const h = e.actor.bones.hand_R, p = e.pos.clone(); h ? p.setFromMatrixPosition(h.matrixWorld) : p.setY(p.y + 1.5); S.D.balls.throw(p, S.slow, e); } } }); }; }

const cut = [['cut'], 3], over = [['over'], 1.4], two = [['cut', 'back'], 2], three = [['cut', 'back', 'flat'], 1.2], point = [['point'], 1], red = [['red'], .8];
/** touches to win: 3. sheet: numbers of the fighter (kinds.js), read: how often he turns a plain cut aside and answers through the next ; level: chances of tricks (moves.js LEVELS) */
export const DUELS = [
  { id: 'd_ginta', who: 'ginta', name: 'Ginta', note: 'Quatorze ans. Il compte ses coups à voix haute.', place: 'square', hello: 'Je ne pleurerai pas, cette fois.', win: 'Vous avez triché ! … Non. Encore demain ?', lose: 'J’ai gagné ? J’ai gagné !', sheet: { read: .12, guard: .16, slip: .1, gap: [1.9, 3.1], ring: 2.8, run: 3, tempo: .76, plans: [cut, over] }, level: { wits: .12, feint: 0, late: 0, window: 1.35 } },
  { id: 'd_shun', who: 'shun', name: 'Shun', note: 'Dix-sept ans, beaucoup d’élan.', place: 'square', hello: 'Je vous préviens, j’ai mangé.', win: 'D’accord. J’avais trop mangé.', lose: 'Le maître dira que c’est la neige.', sheet: { read: .35, guard: .34, slip: .18, gap: [1.4, 2.5], ring: 2.9, run: 3.7, tempo: .85, plans: [cut, over, two] }, level: { wits: .35, feint: .06, late: .08, window: 1.15 } },
  { id: 'd_reiko', who: 'reiko', name: 'Reiko', note: 'Première élève. On la voit après.', place: 'square', hello: 'Mille coupes ce matin. Il m’en reste.', win: 'Bien. Refaites-le demain, sans chance.', lose: 'Vous regardiez mon sabre.', sheet: { read: .6, guard: .4, slip: .5, gap: [.9, 1.8], ring: 3.1, run: 4.5, tempo: 1, plans: [cut, two, three, point] }, level: { wits: .6, feint: .18, late: .18, window: 1 } },
  { id: 'd_iwao1', who: 'iwao', name: 'Maître Tsuruga, la main', note: 'Il ne se presse pas.', place: 'hall', hello: 'Montrez-moi vos mains.', win: 'Les mains savent. Bien.', lose: 'Revenez. Le plancher ne s’use pas.', sheet: { read: .62, guard: .5, slip: .2, gap: [1.4, 2.4], ring: 2.8, run: 3.2, tempo: .9, plans: [cut, over, two, point] }, level: { wits: .62, feint: .1, late: .12, window: 1 } },
  { id: 'd_iwao2', who: 'iwao', name: 'Maître Tsuruga, l’œil', note: 'Il feint, il attend.', place: 'hall', hello: 'Montrez-moi ce que vous voyez.', win: 'Vous avez vu. C’est plus rare que de frapper.', lose: 'Vous avez regardé. Ce n’est pas voir.', sheet: { read: .8, guard: .62, slip: .2, gap: [1.1, 2], ring: 2.9, run: 3.5, tempo: .97, plans: [cut, two, three, point, red] }, level: { wits: .76, feint: .24, late: .26, window: 1 } },
  { id: 'd_iwao3', who: 'iwao', name: 'Maître Tsuruga, le vide', note: 'Tout ce qu’il a enseigné.', place: 'hall', hello: 'Ne me montrez rien.', win: 'Je n’ai plus rien à vous apprendre. Revenez quand même.', lose: 'Il n’y avait rien à prendre. Vous avez pris.', sheet: { read: .97, guard: .82, slip: .1, gap: [.8, 1.6], ring: 3, run: 3.9, tempo: 1.03, plans: [two, three, point, red, [['shove', 'over'], .9], over], phase2: [[['cut', 'back', 'red'], 1.6], [['flat', 'back', 'point'], 1.6], [['leap'], 1.2], [['grab'], .6], [['shove', 'over'], 1]] }, level: { wits: .88, feint: .32, late: .34, window: .95 }, rage: true },
];

export const GOOD = ['Bien.', 'Oui.', 'Voilà.', 'C’est cela.', 'Juste.'], AGAIN = ['Encore. Plus lentement.', 'Regardez.', 'Rien ne presse.', 'Reprenons.'];
export const HELLO = ['Encore vous. Bien.', 'Le plancher est propre. Profitez-en.', 'Posez vos soucis avec vos sandales.'], NIGHT = 'À cette heure ? … Bon. Doucement.';
/** a villager says it once, after the first fall of the hero away from the dojo */
export const POINTER = 'On m’a dit que vous étiez tombé. Au dojo, maître Tsuruga apprend à tomber moins.';
/** modest things: nothing here changes a number of the fight */
export const GIFTS = [
  { id: 'sash', test: d => count(d) >= 4, text: 'Une ceinture indigo', say: 'Prenez cette ceinture. Elle ne vous rendra pas plus fort. Elle tiendra vos vêtements.' },
  { id: 'scroll', test: d => count(d) >= LESSONS.length - (d.noBow ? 1 : 0), text: 'Une calligraphie, au mur du dojo', say: 'J’ai écrit ceci pour vous. Il reste au mur : vous viendrez le lire.' },
  { id: 'tsuba', test: d => d.done.includes('d_iwao3'), text: 'Une garde de sabre en bronze', say: 'La garde de mon premier sabre. Il n’en a plus besoin.' },
];
const count = d => LESSONS.filter(l => d.done.includes(l.id)).length;
