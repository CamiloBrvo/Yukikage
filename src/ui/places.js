// What the traveller knows of the valley: places found, ground walked, the goal he follows, the mark he has put on his map (G.ui.menu.journal).
//
// goal(): { x, y, z, name, kanji, near, mark } or null.   track(id | 'mark' | null)   setMark(x, z) | setMark(null)
// The mark is followed by itself only when nothing else is; when it is taken away, the goal it had replaced comes back.   Emits track{goal}, and toast when the goal is reached.
// Kept in localStorage 'yukikage.map', in cells that do not depend on the size of the world.
const KEY = 'yukikage.map', CELL = 10, OFF = 2048; export const SIGHT = 34;
/** id -> [one character for the seal, full name in Japanese, one line] */
export const PLACES = {
  lac: ['湖', '鏡湖', 'Par temps calme, on y voit deux ciels.'], village: ['村', '雪森村', 'Une rue, des lanternes, et du monde derrière chaque porte.'], pagode: ['塔', '塔の段', 'Cinq toits au-dessus du village, et la cloche qui les garde.'], torii: ['鳥', '鳥居の径', 'Des portes rouges, l’une après l’autre, vers les hauteurs.'],
  bambous: ['竹', '竹林', 'Le vent y parle plus bas qu’ailleurs.'], camp: ['賊', '山賊の砦', 'Des feux, des guetteurs. N’y venez pas les mains vides.'], jardin: ['鯉', '鯉の庭', 'Deux bassins, un pont courbe, une maison de thé.'], pavillon: ['鏡', '鏡の亭', 'Au bout du pont, l’eau de tous les côtés.'],
  moulin: ['臼', '白川の水車', 'La roue tourne lentement, prise à demi dans la glace.'], gorge: ['滝', '氷の帳', 'La chute s’est arrêtée au milieu d’un mot.'], lac_haut: ['氷', '上の湖', 'Une eau si haute que l’hiver n’en part jamais.'], onsen: ['湯', '猿の湯', 'Des singes, de la vapeur, et personne pour se presser.'],
  belvedere: ['風', '三風の見晴らし', 'Trois vents s’y croisent. La vallée tient dans une main.'], corniche: ['岨', '暁の岨道', 'Le chemin est étroit, le soleil y arrive le premier.'], marais: ['沼', '鶴の沼', 'Les grues dansent quand elles se croient seules.'], grotte: ['龍', '龍の洞', 'L’eau entre sous la montagne. On ne sait pas où elle dort.'],
  rizieres: ['田', '棚田', 'Un escalier de neige, taillé par vingt générations.'], hameau: ['花', '風花の里', 'De grands toits de chaume, joints comme des mains.'], col: ['関', '峠の関', 'On y demande votre nom, et où vous allez.'], cimetiere: ['墓', '杉の墓地', 'Les noms s’effacent, les arbres se souviennent.'],
  renard: ['狐', '狐の祠', 'Chaque offrande a déjà été goûtée.'], chateau: ['城', '白鷺城', 'Blanc sur blanc. Seules ses fenêtres le trahissent.'], bois_noir: ['森', '黒い森', 'Même à midi, la neige y paraît bleue.'], charbon: ['炭', '炭焼きの里', 'Leur fumée se voit avant eux.'],
  tour: ['烏', '烏の櫓', 'Une tour brûlée. Quelqu’un y a rallumé un feu.'], peche: ['舟', '漁師の浜', 'La lanterne du ponton s’allume toujours la première.'],
  ferme: ['柿', '柿の里', 'Les derniers kakis brillent dans les branches nues.'], sanctuaire: ['井', '杉の井', 'Une eau claire, gardée par de très vieux cèdres.'], rive: ['渚', '渚の広場', 'Là où la rue du village rencontre le lac.'], dojo: ['鶴', '鶴の道場', 'On y travaille le sabre dès le lever du jour.'], cimes: ['峰', '峰の祠', 'Un petit autel, et toute la vallée à ses pieds.'],
};
/** places added later without a line of their own: a character found from their name */
const GUESS = [[/onsen|bain|source/i, '湯'], [/cascade|chute/i, '滝'], [/ch[âa]teau|fort|ruine/i, '城'], [/temple|monast/i, '寺'], [/sanctuaire|autel|inari/i, '社'], [/pont/i, '橋'], [/col\b|passe|mont|cime|pic|falaise/i, '山'], [/rivi|torrent|ruisseau|gu[ée]/i, '川'], [/auberge|relais/i, '宿'], [/for[êe]t|bois|c[èe]dre/i, '森'], [/cimeti|tombe/i, '墓'], [/hameau|village|ferme/i, '里'], [/./, '道']];
export const lore = r => PLACES[r.id] ?? [r.kanji?.[0] ?? GUESS.find(g => g[0].test(r.name + ' ' + r.id))[1], r.kanji ?? '', r.line ?? ''];
/** distances are counted in steps, as on the signposts */
export const steps = d => `${d < 100 ? Math.round(d / 5) * 5 : Math.round(d / 10) * 10}\u00a0pas`;
const WIND = ['nord', 'nord-est', 'est', 'sud-est', 'sud', 'sud-ouest', 'ouest', 'nord-ouest']; export const bearing = (dx, dz) => { const w = WIND[(Math.round(Math.atan2(dx, -dz) / Math.PI * 4) + 8) % 8]; return /^[eo]/.test(w) ? `à l’${w}` : `au ${w}`; };

export class Journal {
  constructor(G, save) { this.G = G; this.save = save; this.t = 0; this.walked = new Set(); this.views = []; this.track_ = this.prev = null; this.mark = null; this.version = 0; this.last = null; this.fresh = []; try { const d = JSON.parse(localStorage.getItem(KEY)); if (d) { for (const c of d.walked ?? []) this.walked.add(c); this.views = d.views ?? []; this.track_ = d.track ?? null; this.prev = d.prev ?? null; this.mark = Array.isArray(d.mark) ? d.mark : null; } } catch { /* unreadable or private mode */ }
    G.events.on('state', ({ from, to }) => { if (from === 'title' && to === 'play' && !save.data.pos) this.clear(); if (to === 'pause') this.write(); }); addEventListener('pagehide', () => { if (G.state === 'play') this.write(); }); }
  /** a wide view from a height lifts the mist all around (event reveal{x, z, radius}) */
  view(x, z, r) { x = Math.round(x); z = Math.round(z); if (this.views.some(v => v[0] === x && v[1] === z && v[2] >= r)) return; this.views.push([x, z, r]); this.version++; this.write(); }
  clear() { this.walked.clear(); this.views = []; this.track_ = this.prev = this.mark = this.last = null; this.version++; this.write(); }
  write() { this.t = 0; try { localStorage.setItem(KEY, JSON.stringify({ v: 1, walked: [...this.walked], views: this.views, track: this.track_, prev: this.prev, mark: this.mark })); } catch { /* private mode */ } }
  /** journeys saved before this map existed know the ground in another form */
  adopt(Save) { if (this.walked.size || !this.save.walked.size) return; for (const c of this.save.walked) { const [x, z] = Save.centre(c); this.walked.add(this.cell(x, z)); } }
  cell(x, z) { return (Math.floor(x / CELL) + OFF) * 4096 + Math.floor(z / CELL) + OFF; }
  centre(c) { return [(Math.floor(c / 4096) - OFF + .5) * CELL, (c % 4096 - OFF + .5) * CELL]; }
  known() { const S = this.save; return (this.G.world.layout.regions ?? []).filter(r => S.has('seen', r.id)); }
  goal() {
    const W = this.G.world; if (this.track_ === 'mark') { if (!this.mark) return null; const [x, z] = this.mark; return { x, z, y: Math.max(W.water, W.height(x, z)), name: 'Votre repère', kanji: '印', near: 5, mark: true }; }
    const r = this.track_ && (W.layout.regions ?? []).find(r => r.id === this.track_); return r ? { id: r.id, x: r.x, z: r.z, y: Math.max(W.water, W.height(r.x, r.z)), name: r.name, kanji: lore(r)[0], near: r.r >= 60 ? r.r * .9 : Math.min(16, Math.max(7, r.r * .45)) } : null;
  }
  track(id) { this.prev = id === 'mark' && this.track_ !== 'mark' ? this.track_ : null; this.track_ = id; this.write(); this.G.events.emit('track', { goal: this.goal() }); }
  setMark(x, z) { if (x === null) { this.mark = null; if (this.track_ === 'mark') { this.track_ = this.prev; this.prev = null; } } else { this.mark = [+x.toFixed(1), +z.toFixed(1)]; this.track_ ??= 'mark'; } this.write(); this.G.events.emit('track', { goal: this.goal() }); }
  /** while playing: remembers the ground, notices the arrival. Returns the current goal with its distance in .d */
  update(dt) {
    const p = this.G.player?.pos; if (!p) return null; const c = this.cell(p.x, p.z); if (c !== this.last) { this.last = c; if (!this.walked.has(c)) { this.walked.add(c); this.fresh.push(c); } } if ((this.t += dt) > 6) this.write();
    if (this.cached !== this.track_ || this.cachedMark !== this.mark) { this.cached = this.track_; this.cachedMark = this.mark; this.now = this.goal(); } const g = this.now; if (!g) return null; g.d = Math.hypot(g.x - p.x, g.z - p.z);
    if (g.d < g.near) { this.G.events.emit('toast', { text: g.mark ? 'Vous avez atteint votre repère' : `Vous êtes arrivé\u00a0: ${g.name}` }); if (g.mark) this.setMark(null); else this.track(null); return null; } return g;
  }
}
