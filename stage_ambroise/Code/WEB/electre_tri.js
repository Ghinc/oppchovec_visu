// Onglet « ELECTRE TRI » : chaque commune est rangée dans l'une de 4 classes ordonnées en la comparant à 3 profils (limites de classes) qui sont les quartiles
// (Q1, médiane, Q3) de la FRANCE métropolitaine : on mesure la distance au niveau national, pas à la distribution corse. Méthode non compensatoire : une commune passe un profil
// si une majorité pondérée d'indicateurs (niveau de coupe lambda) le passe ; un veto optionnel empêche un indicateur très mauvais d'être compensé.
// Paramètres : electre_tri_parametres.json (produit par Code/Python/construire_electre_tri.py, qui contient l'implémentation de référence utilisée par les tests).
// Les indicateurs sont ceux de l'appli (indicateursCommune, curseurs compris) : l'onglet se recalcule quand on modifie une commune. Ne remplace pas l'indice : lecture complémentaire.
// Chargé avant script.js ; les globales de script.js (indicateursCommune, communeJson, indiceFinale, seuilsJenks, formaterValeur…) ne sont lues qu'à l'appel.

// ---------- Calcul (fonctions pures) ----------

// Profils, seuils et poids prêts à l'emploi. options : vetoActif, opp2Inverse (Opp2 : moins = mieux), qFrac, pFrac, vFrac (sinon valeurs du fichier)
function electrePreparer(params, options = {}) {
    const s = params.seuils, crit = params.criteres;
    const qFrac = options.qFrac ?? s.q_frac, pFrac = options.pFrac ?? s.p_frac, vFrac = options.vFrac ?? s.v_frac;
    const H = crit[0].profils.length;
    const sens = crit.map(c => (options.opp2Inverse && c.cle === 'Opp2' ? -1 : c.sens));
    const profils = Array.from({ length: H }, (_, h) => crit.map((c, j) => (sens[j] === 1 ? c.profils[h] : -c.profils[H - 1 - h])));      // critère à minimiser : opposé, profils renversés pour rester croissants
    const q = crit.map(c => qFrac * c.iqr);
    const p = crit.map((c, j) => Math.max(pFrac * c.iqr, q[j] + 1e-9));
    const v = crit.map((c, j) => (options.vetoActif ? Math.max(vFrac * c.iqr, p[j] + 1e-9) : Infinity));
    return { profils, q, p, v, w: crit.map(c => c.poids), sens, m: crit.length, H };
}

// valeurs brutes d'une commune (dans l'ordre des critères) -> valeurs orientées (plus haut = mieux)
const electreOrienter = (valeurs, prm) => valeurs.map((x, j) => x * prm.sens[j]);

// c_j(a, b) : « a est au moins aussi bon que b » : 1 si a >= b - q, 0 si a <= b - p, linéaire entre les deux
function electreConcordance(ga, gb, q, p) {
    const d = ga - gb;
    if (d >= -q) return 1;
    if (d <= -p) return 0;
    return (d + p) / (p - q);
}

// d_j : veto de b contre « a au moins aussi bon que b » : 0 jusqu'à l'écart p, 1 à partir de l'écart v, linéaire entre les deux
function electreDiscordance(ga, gb, p, v) {
    if (!isFinite(v)) return 0;
    const e = gb - ga;
    if (e <= p) return 0;
    if (e >= v) return 1;
    return (e - p) / (v - p);
}

// sigma = C x produit, sur les critères où d > C, de (1 - d) / (1 - C)
function electreCredibilite(c, d, w) {
    let C = 0;
    for (let j = 0; j < w.length; j++) C += w[j] * c[j];
    let f = 1;
    for (let j = 0; j < w.length; j++) if (d[j] > C) f *= (1 - d[j]) / Math.max(1 - C, 1e-12);
    return C * f;
}

// « a surclasse le profil b » (sens = 'ab') ou « le profil b surclasse a » (sens = 'ba') : détail critère par critère et crédibilité
function electreComparer(a, b, prm, sens) {
    const c = [], d = [];
    for (let j = 0; j < prm.m; j++) {
        if (sens === 'ab') { c.push(electreConcordance(a[j], b[j], prm.q[j], prm.p[j])); d.push(electreDiscordance(a[j], b[j], prm.p[j], prm.v[j])); }
        else { c.push(electreConcordance(b[j], a[j], prm.q[j], prm.p[j])); d.push(electreDiscordance(b[j], a[j], prm.p[j], prm.v[j])); }
    }
    let C = 0;
    for (let j = 0; j < prm.m; j++) C += prm.w[j] * c[j];
    return { c, d, concordance: C, sigma: electreCredibilite(c, d, prm.w) };
}

// Classes d'une commune : 0 (la plus basse) à H (la plus haute) ; pessimiste : plus haut profil surclassé ; optimiste : premier profil strictement préféré à la commune. a : valeurs orientées
function electreClasser(a, prm, lam) {
    const surclasse = [], preferee = [];
    for (let h = 0; h < prm.H; h++) {
        const ab = electreComparer(a, prm.profils[h], prm, 'ab').sigma >= lam;
        surclasse.push(ab);
        preferee.push(electreComparer(a, prm.profils[h], prm, 'ba').sigma >= lam && !ab);
    }
    let pess = 0;
    for (let h = prm.H - 1; h >= 0; h--) if (surclasse[h]) { pess = h + 1; break; }
    let opt = prm.H;
    for (let h = 0; h < prm.H; h++) if (preferee[h]) { opt = h; break; }
    return { pess, opt };
}

// Détail d'une commune pour la fiche : par profil, crédibilité dans les deux sens, concordance et discordance critère par critère
function electreDetail(valeurs, params, options, lam) {
    const prm = electrePreparer(params, options), a = electreOrienter(valeurs, prm);
    const parProfil = prm.profils.map((b, h) => ({ h, ab: electreComparer(a, b, prm, 'ab'), ba: electreComparer(a, b, prm, 'ba') }));
    const cl = electreClasser(a, prm, lam);
    // position de chaque valeur par rapport aux profils : nombre de profils atteints (0 à H)
    const position = a.map((x, j) => prm.profils.filter(b => x >= b[j]).length);
    return { prm, a, parProfil, pess: cl.pess, opt: cl.opt, position };
}

// ---------- Robustesse (méthode de SMAA-TRI) : poids, lambda et seuils tirés au hasard ----------

function electrePrng(graine) {          // mulberry32 : générateur déterministe
    let s = graine >>> 0;
    return () => {
        s = (s + 0x6D2B79F5) >>> 0;
        let t = s;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}
function electreGauss(rng) {
    let u = 0;
    while (u === 0) u = rng();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rng());
}
function electreGamma(rng, a) {          // Marsaglia-Tsang
    if (a < 1) return electreGamma(rng, a + 1) * Math.pow(rng(), 1 / a);
    const d = a - 1 / 3, c = 1 / Math.sqrt(9 * d);
    for (;;) {
        let x, v;
        do { x = electreGauss(rng); v = 1 + c * x; } while (v <= 0);
        v = v * v * v;
        const u = rng();
        if (u < 1 - 0.0331 * x ** 4 || Math.log(u) < 0.5 * x * x + d * (1 - v + Math.log(v))) return d * v;
    }
}
function electreDirichlet(rng, alphas) {
    const g = alphas.map(a => electreGamma(rng, a));
    const t = g.reduce((s, x) => s + x, 0);
    return g.map(x => x / t);
}

// Pour chaque commune : part des tirages qui donnent sa classe pessimiste la plus fréquente, et cette classe. valeursCommunes : tableau de vecteurs de valeurs brutes
function electreStabilite(valeursCommunes, params, options = {}) {
    const cfg = params.robustesse, rng = electrePrng(cfg.graine), n = valeursCommunes.length, H = params.criteres[0].profils.length;
    const cpt = Array.from({ length: n }, () => new Array(H + 1).fill(0));
    const lamMin = cfg.lambda[0], lamMax = cfg.lambda[1];
    for (let t = 0; t < cfg.tirages; t++) {
        const w = electreDirichlet(rng, params.criteres.map(c => c.poids * cfg.concentration_poids));
        const qf = cfg.q_frac[0] + (cfg.q_frac[1] - cfg.q_frac[0]) * rng();
        const pf = qf * (cfg.p_sur_q[0] + (cfg.p_sur_q[1] - cfg.p_sur_q[0]) * rng());
        const lam = lamMin + (lamMax - lamMin) * rng();
        const prm = { ...electrePreparer(params, { ...options, qFrac: qf, pFrac: pf }), w };
        for (let i = 0; i < n; i++) {
            const a = electreOrienter(valeursCommunes[i], prm);
            let pess = 0;
            for (let h = H - 1; h >= 0; h--) if (electreComparer(a, prm.profils[h], prm, 'ab').sigma >= lam) { pess = h + 1; break; }
            cpt[i][pess]++;
        }
    }
    const stabilite = cpt.map(c => Math.max(...c) / cfg.tirages), modale = cpt.map(c => c.indexOf(Math.max(...c)));
    return { stabilite, modale };
}

// ---------- Affichage ----------

const electreEch = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const electreFmt = (x, d = 2) => Number(x).toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d });

let electreParams = null;
let electreCarte = null;
let electreCouche = null;
let electreInitialise = false;
let electreEnCours = false;
// État : réglages choisis par l'utilisateur et résultats par commune (indexés comme electreNoms)
const electreEtat = { lambda: null, veto: false, opp2Inverse: false, carte: 'pessimiste', selection: null, noms: [], pess: [], opt: [], stab: null, modale: null, minuteur: null };

const ELECTRE_COULEURS_INCOMPARABLE = ['#e5e5e5', '#9e9ac8', '#54278f'];             // 0, 1 ou 2 classes d'écart entre les deux règles
const ELECTRE_COULEURS_STABILITE = [[0.5, '#edf8e9'], [0.7, '#bae4b3'], [0.85, '#74c476'], [1.01, '#238b45']];
const ELECTRE_LIB_STABILITE = ['moins de 50 %', '50 à 70 %', '70 à 85 %', '85 % et plus'];

const electreOptions = () => ({ vetoActif: electreEtat.veto, opp2Inverse: electreEtat.opp2Inverse });
const electreClasseInfo = h => electreParams.classes[h];

// valeurs d'une commune dans l'ordre des critères (null si la commune n'a pas ses 10 indicateurs)
function electreValeurs(nom) {
    const v = typeof indicateursCommune !== 'undefined' && indicateursCommune[nom];
    if (!v) return null;
    const r = electreParams.criteres.map(c => Number(v[c.indicateur]));
    return r.every(isFinite) ? r : null;
}

function electreCalculer() {
    const prm = electrePreparer(electreParams, electreOptions());
    const noms = Object.keys(indicateursCommune).sort((a, b) => a.localeCompare(b, 'fr'));
    electreEtat.noms = noms;
    electreEtat.pess = []; electreEtat.opt = [];
    for (const nom of noms) {
        const val = electreValeurs(nom);
        const cl = val ? electreClasser(electreOrienter(val, prm), prm, electreEtat.lambda) : { pess: null, opt: null };
        electreEtat.pess.push(cl.pess); electreEtat.opt.push(cl.opt);
    }
}

// La stabilité est plus longue à calculer (400 tirages) : après le calcul des classes, hors du chemin critique ; on l'invalide quand les indicateurs ou les options changent
function electreCalculerStabilite() {
    clearTimeout(electreEtat.minuteur);
    electreEtat.stab = null;
    electreEtat.minuteur = setTimeout(() => {
        const vals = electreEtat.noms.map(electreValeurs);
        if (vals.some(v => !v)) return;
        const r = electreStabilite(vals, electreParams, electreOptions());
        electreEtat.stab = r.stabilite; electreEtat.modale = r.modale;
        electreRedessiner(false);
    }, 30);
}

function electreIndex(nom) { return electreEtat.noms.indexOf(nom); }

function electreCouleurCommune(nom) {
    const i = electreIndex(nom);
    if (i < 0 || electreEtat.pess[i] === null) return '#cccccc';
    const mode = electreEtat.carte;
    if (mode === 'pessimiste') return electreClasseInfo(electreEtat.pess[i]).couleur;
    if (mode === 'optimiste') return electreClasseInfo(electreEtat.opt[i]).couleur;
    if (mode === 'incomparable') return ELECTRE_COULEURS_INCOMPARABLE[Math.min(2, electreEtat.opt[i] - electreEtat.pess[i])];
    if (!electreEtat.stab) return '#eeeeee';
    return ELECTRE_COULEURS_STABILITE.find(([s]) => electreEtat.stab[i] < s)[1];
}

function electreStyle(nom) {
    const choisie = nom === electreEtat.selection;
    return { fillColor: electreCouleurCommune(nom), color: choisie ? '#d00000' : '#333', weight: choisie ? 3 : 0.6, fillOpacity: 0.88 };
}

function electreInfobulle(nom) {
    const i = electreIndex(nom);
    if (i < 0 || electreEtat.pess[i] === null) return `<strong>${electreEch(nom)}</strong>`;
    const p = electreClasseInfo(electreEtat.pess[i]).court, o = electreClasseInfo(electreEtat.opt[i]).court;
    return `<strong>${electreEch(nom)}</strong><br>${p === o ? p : `${p} (pessimiste) · ${o} (optimiste)`}` + (electreEtat.stab ? `<br>stabilité ${electreFmt(100 * electreEtat.stab[i], 0)} %` : '');
}

function electreLegende() {
    const pastille = c => `<i style="background:${c}"></i>`;
    const mode = electreEtat.carte;
    let titre, lignes;
    if (mode === 'pessimiste' || mode === 'optimiste') {
        titre = `Classe (règle ${mode})`;
        lignes = electreParams.classes.map(c => `<div class="electre-classe">${pastille(c.couleur)}${electreEch(c.libelle)}</div>`);
    } else if (mode === 'incomparable') {
        titre = 'Écart entre les deux règles';
        lignes = ['identiques (comparable)', '1 classe d\'écart', '2 classes d\'écart ou plus'].map((l, k) => `<div class="electre-classe">${pastille(ELECTRE_COULEURS_INCOMPARABLE[k])}${l}</div>`);
    } else {
        titre = 'Stabilité de la classe';
        lignes = ELECTRE_COULEURS_STABILITE.map(([, c], k) => `<div class="electre-classe">${pastille(c)}${ELECTRE_LIB_STABILITE[k]}</div>`);
        if (!electreEtat.stab) lignes.push('<div class="electre-petit">calcul en cours…</div>');
    }
    document.getElementById('electre-legende').innerHTML = `<h3>${titre}</h3>${lignes.join('')}`;
}

function electreClasseJenks(nom) {          // classe (0 à 4) de l'indice actuel de la commune, pour comparer
    if (typeof indiceFinale === 'undefined' || typeof seuilsJenks === 'undefined' || indiceFinale[nom] === undefined) return null;
    const s = seuilsJenks.oppchovec;
    for (let i = 1; i < s.length; i++) if (indiceFinale[nom] <= s[i]) return i - 1;
    return s.length - 2;
}

function electreResumeHtml() {
    const H = electreParams.classes.length, n = electreEtat.pess.filter(x => x !== null).length;
    const cp = new Array(H).fill(0), co = new Array(H).fill(0);
    let incomp = 0;
    electreEtat.pess.forEach((p, i) => { if (p === null) return; cp[p]++; co[electreEtat.opt[i]]++; if (p !== electreEtat.opt[i]) incomp++; });
    const cal = electreParams.calibrage_france.resultats.find(r => Math.abs(r.lambda - electreEtat.lambda) <= 0.025);
    const pct = (k, t) => `${electreFmt(100 * k / t, 0)} %`;
    const lignes = electreParams.classes.map((c, h) => `<tr><td><i class="electre-pastille" style="background:${c.couleur}"></i>${electreEch(c.libelle)}</td><td>${cp[h]}</td><td>${co[h]}</td>` +
        `<td>${cal ? electreFmt(cal.pessimiste[h], 0) + ' %' : '—'}</td></tr>`).join('');
    // croisement avec les classes de Jenks de l'indice actuel (règle pessimiste)
    const ndj = (typeof seuilsJenks !== 'undefined' && seuilsJenks.oppchovec) ? seuilsJenks.oppchovec.length - 1 : 0;
    let croise = '';
    if (ndj) {
        const m = Array.from({ length: H }, () => new Array(ndj).fill(0));
        electreEtat.noms.forEach((nom, i) => { const j = electreClasseJenks(nom); if (j !== null && electreEtat.pess[i] !== null) m[electreEtat.pess[i]][j]++; });
        croise = `<h5>Comparé aux classes de l'indice actuel (Jenks, 5 classes)</h5><table class="electre-table electre-croise"><tr><th>ELECTRE TRI (pessimiste)</th>${Array.from({ length: ndj }, (_, j) => `<th>${j + 1}</th>`).join('')}</tr>` +
            electreParams.classes.map((c, h) => `<tr><td>${electreEch(c.court)}</td>${m[h].map(x => `<td>${x || '·'}</td>`).join('')}</tr>`).join('') + `</table>` +
            `<div class="electre-petit">Colonnes : classe de Jenks de l'indice, de la plus basse (1) à la plus haute (${ndj}). Les deux lectures sont liées mais pas identiques : ELECTRE TRI compare à la France et ne laisse pas un indicateur très haut en compenser un très bas.</div>`;
    }
    const stab = electreEtat.stab ? `Stabilité médiane de la classe : <strong>${electreFmt(100 * [...electreEtat.stab].sort((a, b) => a - b)[Math.floor(n / 2)], 0)} %</strong> (400 tirages de poids, de λ et de seuils).` : 'Stabilité : calcul en cours…';
    return `<h4>Toute la Corse · λ = ${electreFmt(electreEtat.lambda)}</h4>` +
        `<table class="electre-table"><tr><th>Classe</th><th>Pessimiste</th><th>Optimiste</th><th title="Part des communes de France métropolitaine dans cette classe (règle pessimiste), avec les mêmes paramètres${cal ? ` (λ = ${electreFmt(cal.lambda)})` : ''}">France</th></tr>${lignes}</table>` +
        `<div class="electre-petit">${n} communes. <strong>${incomp}</strong> communes sont incomparables à un profil : leur classe diffère selon la règle (fortes sur certains indicateurs, faibles sur d'autres). ${stab}` +
        `${cal ? '' : ' La colonne France n\'existe que pour λ de 0,50 à 0,85.'}</div>` + croise;
}

function electreCommuneHtml(nom) {
    const i = electreIndex(nom), val = electreValeurs(nom);
    if (i < 0 || !val) return `<span class="electre-petit">Données introuvables pour ${electreEch(nom)}.</span>`;
    const d = electreDetail(val, electreParams, electreOptions(), electreEtat.lambda), crit = electreParams.criteres, prm = d.prm;
    const chip = h => { const c = electreClasseInfo(h); return `<span class="electre-puce" style="background:${c.couleur}">${electreEch(c.court)}</span>`; };
    const meta = typeof META_INDICATEURS !== 'undefined' ? META_INDICATEURS : {};
    const fmtVal = (c, x) => (typeof formaterValeur === 'function' && meta[c.indicateur] ? formaterValeur(meta[c.indicateur], x) : electreFmt(x, 2));
    const fmtNum = (c, x) => electreFmt(x * ((meta[c.indicateur] && meta[c.indicateur].facteur) || 1), meta[c.indicateur] ? meta[c.indicateur].decimales : 2);          // sans unité : elle est donnée avec la valeur
    const jenks = electreClasseJenks(nom);
    const indice = typeof indiceFinale !== 'undefined' && indiceFinale[nom] !== undefined ? `${electreFmt(indiceFinale[nom])} / 10${jenks !== null ? ` (classe de Jenks ${jenks + 1} sur 5)` : ''}` : '—';
    const profilNom = ['Q1 national', 'Médiane nationale', 'Q3 national'];
    const profilInfo = ['Premier quartile des communes de France métropolitaine : 25 % d\'entre elles sont en dessous', 'Médiane des communes de France métropolitaine', 'Troisième quartile : 25 % des communes de France métropolitaine sont au-dessus'];
    const lignesProfils = d.parProfil.map(({ h, ab, ba }) => {
        const ok = ab.sigma >= electreEtat.lambda;
        return `<tr><td title="${electreEch(profilInfo[h] || '')}">${profilNom[h] || 'Profil ' + (h + 1)}</td><td>${electreFmt(ab.sigma)}</td><td>${electreFmt(ba.sigma)}</td><td>${ok ? '<span class="electre-ok">surclasse ✓</span>' : 'ne surclasse pas'}</td></tr>`;
    }).join('');
    const lignesInd = crit.map((c, j) => `<tr><td title="${electreEch(c.provenance)}">${electreEch(c.cle)}</td><td>${fmtVal(c, val[j])}</td><td>${fmtNum(c, c.profils[0])}</td><td>${fmtNum(c, c.profils[1])}</td><td>${fmtNum(c, c.profils[2])}</td>` +
        `<td>${chip(d.position[j])}</td><td>${electreFmt(100 * c.poids, 1)} %</td></tr>`).join('');
    // ce qui retient la commune : critères qui lui coûtent le plus pour passer le prochain profil
    let retient = '';
    if (d.pess < prm.H) {
        const h = d.pess, ab = d.parProfil[h].ab;
        const manque = electreEtat.lambda - ab.sigma;
        const pen = crit.map((c, j) => ({ cle: c.cle, perte: prm.w[j] * (1 - ab.c[j]), veto: ab.d[j] > ab.concordance })).filter(x => x.perte > 1e-9).sort((x, y) => y.perte - x.perte).slice(0, 3);
        retient = `<div class="electre-petit">Pour atteindre la classe « ${electreEch(electreClasseInfo(h + 1).court)} », il lui manque <strong>${electreFmt(Math.max(0, manque))}</strong> de crédibilité face au profil « ${profilNom[h]} »` +
            (pen.length ? ` ; les indicateurs qui la retiennent le plus : ${pen.map(x => `<strong>${electreEch(x.cle)}</strong> (−${electreFmt(x.perte, 3)}${x.veto ? ', veto' : ''})`).join(', ')}.` : '.') + '</div>';
    } else retient = '<div class="electre-petit">Elle surclasse les trois profils : classe la plus haute.</div>';
    const stab = electreEtat.stab ? `<div>Stabilité de la classe : <strong>${electreFmt(100 * electreEtat.stab[i], 0)} %</strong> des tirages (poids, λ et seuils) donnent « ${electreEch(electreClasseInfo(electreEtat.modale[i]).court)} ».</div>` : '<div class="electre-petit">Stabilité : calcul en cours…</div>';
    return `<h4>${electreEch(nom)}</h4>` +
        `<div class="electre-classes">Règle pessimiste : ${chip(d.pess)} · règle optimiste : ${chip(d.opt)}${d.pess !== d.opt ? ' · <strong>incomparable à un profil</strong>' : ''}</div>${stab}` +
        `<div class="electre-petit">Indice actuel : ${indice}.</div>` +
        `<h5>Comparaison aux niveaux nationaux (λ = ${electreFmt(electreEtat.lambda)})</h5>` +
        `<table class="electre-table"><tr><th>Profil</th><th title="Crédibilité que la commune soit au moins aussi bonne que le profil">Commune ≥ profil</th><th title="Crédibilité que le profil soit au moins aussi bon que la commune">Profil ≥ commune</th><th>Résultat</th></tr>${lignesProfils}</table>` +
        retient +
        `<h5>Indicateurs</h5><table class="electre-table"><tr><th>Indicateur</th><th>Valeur</th><th title="Premier quartile national">Q1</th><th title="Médiane nationale">Médiane</th><th title="Troisième quartile national">Q3</th><th title="Classe que la valeur atteindrait seule">Position</th><th>Poids</th></tr>${lignesInd}</table>` +
        `<div class="electre-petit">Position : classe que la valeur atteindrait seule. Q1, médiane et Q3 : quartiles des communes de France métropolitaine (mêmes unités que la valeur).${electreEtat.opp2Inverse ? ' Opp2 est ici compté « moins = mieux » : ses profils sont lus à l\'envers.' : ''}</div>`;
}

function electreRedessiner(recalculer = true) {
    if (!electreInitialise) return;
    if (recalculer) { electreCalculer(); electreCalculerStabilite(); }
    electreCouche.eachLayer(l => { l.setStyle(electreStyle(l._electreNom)); l.setTooltipContent(electreInfobulle(l._electreNom)); if (l._electreNom === electreEtat.selection) l.bringToFront(); });
    electreLegende();
    document.getElementById('electre-resume').innerHTML = electreResumeHtml();
    document.getElementById('electre-fiche').innerHTML = electreEtat.selection ? electreCommuneHtml(electreEtat.selection) : '<span class="electre-petit">Cliquez sur une commune pour voir pourquoi elle est rangée dans sa classe.</span>';
}

function electreSelectionner(nom) {
    electreEtat.selection = nom;
    electreRedessiner(false);
}

// Appelé par script.js quand les indicateurs ou p_k changent (curseurs du panneau commune)
function electreRafraichir() { if (electreInitialise) electreRedessiner(true); }

function electreMajLambda(valeur) {
    electreEtat.lambda = valeur;
    document.getElementById('electre-lambda-val').textContent = electreFmt(valeur);
}

async function initialiserOngletElectre() {
    if (electreEnCours) return;
    if (electreInitialise) { setTimeout(() => { electreCarte.invalidateSize(); }, 100); return; }
    if (typeof communeJson === 'undefined' || !communeJson || !communeJson.features || typeof indicateursCommune === 'undefined' || !Object.keys(indicateursCommune).length) {          // appli pas encore chargée : on réessaie
        setTimeout(() => { if (document.getElementById('electretab').classList.contains('active')) initialiserOngletElectre(); }, 400);
        return;
    }
    electreEnCours = true;
    try {
        const r = await fetch(BASE_PATH + 'electre_tri_parametres.json?v=20261025a');
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        electreParams = await r.json();
    } catch (e) {
        console.warn('ELECTRE TRI : paramètres non chargés', e);
        document.getElementById('electre-resume').textContent = 'Paramètres d\'ELECTRE TRI indisponibles.';
        electreEnCours = false;
        return;
    }
    electreInitialise = true;
    electreEnCours = false;
    const lam = electreParams.lambda;
    const curseur = document.getElementById('electre-lambda');
    curseur.min = lam.min; curseur.max = lam.max; curseur.step = lam.pas; curseur.value = lam.defaut;
    electreMajLambda(lam.defaut);
    electreCarte = L.map(document.getElementById('map-electre'), { center: [42.0, 9.0], zoom: 7.6, zoomSnap: 0.1, zoomDelta: 0.1, attributionControl: false });
    electreCarte.getContainer().style.backgroundColor = '#ffffff';
    electreCalculer();
    electreCouche = L.geoJSON(communeJson, {
        style: f => electreStyle(f.properties.nom),
        onEachFeature: (f, layer) => {
            layer._electreNom = f.properties.nom;
            layer.bindTooltip(electreInfobulle(f.properties.nom), { sticky: true });
            layer.on('click', () => electreSelectionner(f.properties.nom));
        },
    }).addTo(electreCarte);
    curseur.addEventListener('input', () => { electreMajLambda(Number(curseur.value)); electreRedessiner(true); });
    document.getElementById('electre-carte').addEventListener('change', function () { electreEtat.carte = this.value; electreRedessiner(false); });
    document.getElementById('electre-veto').addEventListener('change', function () { electreEtat.veto = this.checked; electreRedessiner(true); });
    document.getElementById('electre-opp2').addEventListener('change', function () { electreEtat.opp2Inverse = this.checked; electreRedessiner(true); });
    electreRedessiner(false);
    electreCalculerStabilite();
    setTimeout(() => { electreCarte.invalidateSize(); electreCarte.fitBounds(electreCouche.getBounds(), { padding: [8, 8], animate: false }); }, 150);
}

// Ouverture de l'onglet : l'initialisation est déclenchée ici (comme pour l'Évolution) ; panneau latéral masqué dans cet onglet
if (typeof document !== 'undefined' && typeof document.addEventListener === 'function') {
    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll('.tab-button').forEach(b => b.addEventListener('click', () => {
            const ici = b.getAttribute('data-tab') === 'electretab';
            document.body.classList.toggle('mode-electre', ici);
            if (ici && !(typeof echelleEstEPCI === 'function' && echelleEstEPCI())) setTimeout(initialiserOngletElectre, 0);       // à l'échelle EPCI : bandeau, pas de calcul
            setTimeout(() => { window.dispatchEvent(new Event('resize')); if (electreCarte) electreCarte.invalidateSize(); }, 150);
        }));
    });
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        electrePreparer, electreOrienter, electreConcordance, electreDiscordance, electreCredibilite, electreComparer, electreClasser, electreDetail,
        electrePrng, electreGamma, electreDirichlet, electreStabilite,
    };
}
