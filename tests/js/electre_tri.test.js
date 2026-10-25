'use strict';
// Onglet ELECTRE TRI : calcul (electre_tri.js) comparé à l'implémentation de référence Python (construire_electre_tri.py, validée contre py-mcda).
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { lireJson, WEB, RACINE } = require('./helpers/outils');
const E = require(path.join(WEB, 'electre_tri.js'));

const params = lireJson('electre_tri_parametres.json');
const data = lireJson('data_scores_0_10.json');
const reference = JSON.parse(fs.readFileSync(path.join(RACINE, 'tests', 'fixtures', 'electre_tri_reference.json'), 'utf8'));
const profilsFrance = JSON.parse(fs.readFileSync(path.join(RACINE, 'stage_ambroise', 'Données', 'electre_tri', 'profils_france.json'), 'utf8'));
const INDICATEURS = params.criteres.map((c) => c.cle);
const communes = reference.communes;
const valeurs = communes.map((c) => INDICATEURS.map((k) => Number(data[c][k])));

function classes(lam, options) {
  const prm = E.electrePreparer(params, options);
  const r = valeurs.map((v) => E.electreClasser(E.electreOrienter(v, prm), prm, lam));
  return { pess: r.map((x) => x.pess), opt: r.map((x) => x.opt) };
}

test('formules : concordance partielle, discordance et crédibilité sur des cas calculés à la main', () => {
  // q = 1, p = 3 : écart >= -1 -> 1 ; <= -3 -> 0 ; linéaire entre (écart -2 -> 0,5)
  assert.equal(E.electreConcordance(10, 10, 1, 3), 1);
  assert.equal(E.electreConcordance(9, 10, 1, 3), 1);
  assert.equal(E.electreConcordance(8, 10, 1, 3), 0.5);
  assert.equal(E.electreConcordance(7, 10, 1, 3), 0);
  assert.equal(E.electreConcordance(0, 10, 1, 3), 0);
  // p = 3, v = 7 : écart <= 3 -> 0 ; >= 7 -> 1 ; 5 -> 0,5 ; sans veto -> 0
  assert.equal(E.electreDiscordance(10, 13, 3, 7), 0);
  assert.equal(E.electreDiscordance(10, 15, 3, 7), 0.5);
  assert.equal(E.electreDiscordance(10, 17, 3, 7), 1);
  assert.equal(E.electreDiscordance(10, 100, 3, Infinity), 0);
  // crédibilité : C = 0,5 + 0,3 = 0,8 ; le critère 3 a d = 0,9 > C -> facteur (1 - 0,9) / (1 - 0,8) = 0,5 -> 0,4
  assert.ok(Math.abs(E.electreCredibilite([1, 1, 0], [0, 0, 0.9], [0.5, 0.3, 0.2]) - 0.4) < 1e-12);
  assert.ok(Math.abs(E.electreCredibilite([1, 1, 0], [0, 0, 0.5], [0.5, 0.3, 0.2]) - 0.8) < 1e-12, 'd <= C : pas de réduction');
});

test('paramètres : poids qui somment à 1, 3 profils croissants, 4 classes, fichier cohérent avec les quartiles de la France', () => {
  assert.equal(params.criteres.length, 10);
  assert.ok(Math.abs(params.criteres.reduce((s, c) => s + c.poids, 0) - 1) < 1e-12);
  assert.equal(params.classes.length, 4);
  for (const c of params.criteres) {
    assert.equal(c.profils.length, 3, c.cle);
    assert.ok(c.profils[0] <= c.profils[1] && c.profils[1] <= c.profils[2], `${c.cle} croissants`);
    assert.ok(c.iqr > 0, `${c.cle} : écart interquartile positif`);
    const f = profilsFrance.profils[c.cle];
    assert.deepEqual(c.profils, [f.q1, f.mediane, f.q3], `${c.cle} : profils = quartiles de profils_france.json`);
    assert.ok(c.provenance && c.provenance.length > 20, `${c.cle} : provenance`);
  }
  // poids de l'indice : 1/12 par indicateur de Opp et de Vec, 1/6 par indicateur de Cho
  for (const c of params.criteres) assert.ok(Math.abs(c.poids - (c.dimension === 'Cho' ? 1 / 6 : 1 / 12)) < 1e-12, c.cle);
  assert.ok(params.lambda.min <= params.lambda.defaut && params.lambda.defaut <= params.lambda.max);
  // calibrage de la France : chaque ligne somme à 100 %
  for (const r of params.calibrage_france.resultats) for (const k of ['pessimiste', 'optimiste']) assert.ok(Math.abs(r[k].reduce((s, x) => s + x, 0) - 100) < 0.5, `${k} λ=${r.lambda}`);
});

test('le JavaScript redonne exactement les classes de la référence Python, sur les 360 communes et toute la grille de paramètres', () => {
  assert.equal(communes.length, 360);
  const cles = Object.keys(reference.grille);
  assert.ok(cles.length >= 17, `${cles.length} jeux de paramètres`);
  for (const cle of cles) {
    const g = reference.grille[cle];
    const opt = { vetoActif: g.veto !== null, opp2Inverse: g.opp2_inverse };
    if (g.veto !== null) opt.vFrac = g.veto;
    if (g.q_frac !== undefined) { opt.qFrac = g.q_frac; opt.pFrac = g.p_frac; }
    const r = classes(g.lambda, opt);
    const ecarts = communes.filter((c, i) => r.pess[i] !== g.pessimiste[i] || r.opt[i] !== g.optimiste[i]);
    assert.deepEqual(ecarts, [], `${cle} : ${ecarts.length} communes différentes (${ecarts.slice(0, 4)})`);
  }
});

test('propriétés : la classe pessimiste ne dépasse jamais l\'optimiste, et monte quand lambda baisse ; le veto ne peut que baisser la classe pessimiste', () => {
  let prec = null;
  for (const lam of [0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55]) {
    const r = classes(lam, {});
    r.pess.forEach((p, i) => assert.ok(p <= r.opt[i], `λ=${lam} ${communes[i]}`));
    if (prec) r.pess.forEach((p, i) => assert.ok(p >= prec[i], `pessimiste monotone en λ : ${communes[i]}`));
    prec = r.pess;
  }
  const sans = classes(0.7, {}), avec = classes(0.7, { vetoActif: true });
  sans.pess.forEach((p, i) => assert.ok(avec.pess[i] <= p, `le veto ne relève jamais une classe : ${communes[i]}`));
});

test('sens inversé d\'Opp2 : profils renversés et opposés, croissants ; deux inversions successives = rien', () => {
  const normal = E.electrePreparer(params, {}), inverse = E.electrePreparer(params, { opp2Inverse: true });
  const j = INDICATEURS.indexOf('Opp2');
  assert.deepEqual(inverse.profils.map((b) => b[j]), [-params.criteres[j].profils[2], -params.criteres[j].profils[1], -params.criteres[j].profils[0]]);
  for (let h = 1; h < 3; h++) assert.ok(inverse.profils[h][j] >= inverse.profils[h - 1][j]);
  assert.equal(inverse.sens[j], -1);
  for (let k = 0; k < INDICATEURS.length; k++) if (k !== j) { assert.deepEqual(inverse.profils.map((b) => b[k]), normal.profils.map((b) => b[k])); assert.equal(inverse.sens[k], 1); }
  // comparaison d'une valeur à elle-même : la valeur orientée est l'opposée
  assert.deepEqual(E.electreOrienter([1, 2, 3], { sens: [1, -1, 1] }), [1, -2, 3]);
});

test('détail d\'une commune : crédibilités cohérentes avec les classes', () => {
  const i = communes.indexOf('Ajaccio'), prm = E.electrePreparer(params, {});
  const d = E.electreDetail(valeurs[i], params, {}, 0.7);
  const r = E.electreClasser(E.electreOrienter(valeurs[i], prm), prm, 0.7);
  assert.equal(d.pess, r.pess);
  assert.equal(d.opt, r.opt);
  assert.equal(d.parProfil.length, 3);
  for (const { ab, ba } of d.parProfil) {
    assert.ok(ab.sigma >= 0 && ab.sigma <= 1 && ba.sigma >= 0 && ba.sigma <= 1);
    assert.equal(ab.c.length, 10);
    assert.ok(Math.abs(ab.concordance - ab.c.reduce((s, x, j) => s + x * prm.w[j], 0)) < 1e-12);
  }
  // classe pessimiste = nombre de profils surclassés en partant du haut jusqu'au premier surclassé
  const surcl = d.parProfil.map((p) => p.ab.sigma >= 0.7);
  const attendu = surcl.lastIndexOf(true) + 1;
  assert.equal(d.pess, attendu);
  assert.equal(d.position.length, 10);
  d.position.forEach((x) => assert.ok(x >= 0 && x <= 3));
});

test('robustesse : tirages déterministes, stabilité dans ]0, 1], médiane proche de la référence Python', () => {
  const a = E.electreStabilite(valeurs, params), b = E.electreStabilite(valeurs, params);
  assert.deepEqual(a.stabilite, b.stabilite, 'même graine -> mêmes résultats');
  assert.equal(a.stabilite.length, 360);
  a.stabilite.forEach((s, i) => assert.ok(s > 0 && s <= 1, communes[i]));
  const triee = [...a.stabilite].sort((x, y) => x - y), mediane = triee[180];
  assert.ok(Math.abs(mediane - reference.stabilite.mediane) < 0.06, `médiane JS ${mediane} contre Python ${reference.stabilite.mediane}`);
  const part80 = a.stabilite.filter((s) => s >= 0.8).length / 360;
  assert.ok(Math.abs(part80 - reference.stabilite.part_au_moins_80_pct) < 0.1, `part >= 80 % : JS ${part80} contre Python ${reference.stabilite.part_au_moins_80_pct}`);
  // les classes les plus fréquentes sont celles de la référence pour la grande majorité des communes
  const accord = a.modale.filter((m, i) => m === reference.stabilite.classe_modale[i]).length / 360;
  assert.ok(accord > 0.9, `classe modale en accord avec Python : ${accord}`);
});

test('tirages : Dirichlet de somme 1 et de moyenne alpha / somme(alpha) ; gamma de moyenne alpha', () => {
  const rng = E.electrePrng(7), alphas = [3.3, 6.7, 3.3];
  const somme = [0, 0, 0], N = 4000;
  for (let t = 0; t < N; t++) {
    const w = E.electreDirichlet(rng, alphas);
    assert.ok(Math.abs(w.reduce((s, x) => s + x, 0) - 1) < 1e-12);
    w.forEach((x, k) => { somme[k] += x / N; });
  }
  const total = alphas.reduce((s, x) => s + x, 0);
  alphas.forEach((a, k) => assert.ok(Math.abs(somme[k] - a / total) < 0.01, `composante ${k} : ${somme[k]}`));
  let g = 0;
  for (let t = 0; t < N; t++) g += E.electreGamma(rng, 5) / N;
  assert.ok(Math.abs(g - 5) < 0.15, `moyenne de gamma(5) : ${g}`);
});
