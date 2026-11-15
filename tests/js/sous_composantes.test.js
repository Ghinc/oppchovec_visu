'use strict';
// Curseurs par sous-composante : formules identiques aux données, parts d'emploi couplées, logique « brouillon puis Recalculer ».
const test = require('node:test');
const assert = require('node:assert/strict');
const { chargerApp, afficherCommune, photo, lireJson, prng } = require('./helpers/outils');

const data = lireJson('data_scores_0_10.json');
const communes = Object.keys(data);
const DECOMPOSES = { Opp3: 'Indicateur_Opp3', Opp4: 'Indicateur_Opp4', Cho1: 'Indicateur_Cho1', Vec2: 'Indicateur_Vec2', Vec3: 'Indicateur_Vec3' };
const somme = (o) => Object.values(o).reduce((a, b) => a + b, 0);
const proche = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const plat = (x) => JSON.parse(JSON.stringify(x));   // objets du bac à sable -> objets ordinaires
const normaliser = (s) => String(s).replace(/[  ]/g, ' ');

test('chaque indicateur décomposé se recompose exactement depuis ses sous-composantes, pour les 360 communes', async () => {
  const app = await chargerApp();
  for (const [court, nom] of Object.entries(DECOMPOSES)) {
    let pire = 0;
    for (const c of communes) {
      const sc = JSON.stringify(app.ev(`sousComposantesOrigine[${JSON.stringify(c)}].${nom}`));
      pire = Math.max(pire, Math.abs(app.ev(`SOUS_COMPOSANTES.${nom}.calcul(${sc})`) - data[c][court]));
    }
    assert.ok(pire < 1e-9, `${court} : écart max ${pire}`);
  }
});

test('bornes figées des sous-composantes = min et max réels ; aucune composante n\'est constante', async () => {
  const app = await chargerApp();
  const constantes = [];
  for (const [court, nom] of Object.entries(DECOMPOSES)) {
    for (const comp of Object.keys(app.ev(`SOUS_COMPOSANTES.${nom}.composantes`))) {
      const vals = communes.map((c) => app.ev(`sousComposantesOrigine[${JSON.stringify(c)}].${nom}.${comp}`));
      const b = app.ev(`bornesSousComp.${nom}.${comp}`);
      assert.equal(b.min, Math.min(...vals), `${court}.${comp} min`);
      assert.equal(b.max, Math.max(...vals), `${court}.${comp} max`);
      if (b.min === b.max) constantes.push(`${court}.${comp}`);
    }
  }
  assert.deepEqual(constantes, []);
});

test('redistribuerParts : le total est conservé, aucune part négative, les autres parts gardent leurs proportions (500 tirages)', async () => {
  const app = await chargerApp();
  const alea = prng(42);
  const cles = ['stable', 'autres', 'chomeur'];
  for (let i = 0; i < 500; i++) {
    const brutes = cles.map(() => alea());
    const total = 100;
    const parts = Object.fromEntries(cles.map((k, j) => [k, (brutes[j] / brutes.reduce((a, b) => a + b, 0)) * total]));
    const comp = cles[Math.floor(alea() * cles.length)];
    const cible = alea() * 130 - 15;                                       // y compris hors de [0, 100] : doit être borné
    app.ev(`globalThis.__p = ${JSON.stringify(parts)}`);
    app.ev(`redistribuerParts(__p, ${JSON.stringify(comp)}, ${cible})`);
    const apres = app.ev('JSON.parse(JSON.stringify(__p))');
    assert.ok(proche(somme(apres), total, 1e-12), `total ${somme(apres)}`);
    assert.ok(Object.values(apres).every((v) => v >= -1e-12), 'part négative');
    assert.ok(proche(apres[comp], Math.min(Math.max(cible, 0), total), 1e-12), 'la part modifiée prend la valeur demandée (bornée)');
    const autres = cles.filter((k) => k !== comp);
    const reste = total - parts[comp];
    if (reste > 1e-9 && apres[comp] < total - 1e-9) {
      for (const k of autres) assert.ok(proche(apres[k] / (total - apres[comp]), parts[k] / reste, 1e-9), `proportion de ${k}`);
    }
  }
});

test('redistribuerParts : cas limites (autres parts nulles, part portée au total)', async () => {
  const app = await chargerApp();
  app.ev('globalThis.__p = { stable: 100, autres: 0, chomeur: 0 }');
  app.ev("redistribuerParts(__p, 'stable', 60)");
  assert.deepEqual(plat(app.ev('__p')), { stable: 60, autres: 20, chomeur: 20 });
  app.ev('globalThis.__q = { stable: 50, autres: 30, chomeur: 20 }');
  app.ev("redistribuerParts(__q, 'autres', 100)");
  const q = plat(app.ev('__q'));
  assert.equal(q.autres, 100);
  assert.ok(Object.entries(q).filter(([k]) => k !== 'autres').every(([, v]) => Math.abs(v) < 1e-12));
});

test('déplacer un curseur de sous-composante met à jour la valeur affichée de l\'indicateur sans toucher aux résultats (brouillon)', async () => {
  const app = await chargerApp();
  const { inputs } = afficherCommune(app, 'Bastia');
  const avant = photo(app);
  const o = app.ev('JSON.parse(JSON.stringify(sousComposantesCommune.Bastia.Indicateur_Opp4))');
  inputs.Indicateur_Opp4__fibre.value = '0';
  app.ev("majSousComposante('Indicateur_Opp4', 'fibre')");
  // fibre ramenée à la fibre minimale corse (0) => (4G + débit + 0) / 3
  assert.match(normaliser(app.elements.get('Indicateur_Opp4_val').innerText), new RegExp('^\\d+ % · ' + ((o.g4 + o.debit) / 3).toFixed(1).replace('.', ',') + ' %'));
  assert.match(normaliser(app.elements.get('Indicateur_Opp4__fibre_val').innerText), /^0 % · 0 %$/);
  assert.deepEqual(photo(app), avant, 'rien ne doit changer tant que « Recalculer » n\'est pas cliqué');
  assert.equal(app.ev("sousComposantesCommune.Bastia.Indicateur_Opp4.fibre"), o.fibre);
});

test('« Recalculer » applique le brouillon : l\'indicateur suit sa formule, seule la commune change, « Réinitialiser » annule', async () => {
  const app = await chargerApp();
  const depart = photo(app);
  const { inputs } = afficherCommune(app, 'Bastia');
  const o = app.ev('JSON.parse(JSON.stringify(sousComposantesCommune.Bastia.Indicateur_Opp4))');
  inputs.Indicateur_Opp4__fibre.value = '0';
  app.ev("majSousComposante('Indicateur_Opp4', 'fibre')");
  app.ev("recalculerIndice('Bastia')");
  const apres = photo(app);
  assert.ok(proche(apres.ind.Bastia.Indicateur_Opp4, (o.g4 + o.debit + 0) / 3));
  assert.equal(app.ev('sousComposantesCommune.Bastia.Indicateur_Opp4.fibre'), 0);
  assert.ok(apres.indice.Bastia < depart.indice.Bastia);
  const autres = Object.keys(depart.indice).filter((c) => c !== 'Bastia' && depart.indice[c] !== apres.indice[c]);
  assert.deepEqual(autres, []);
  app.ev("reinitialiserValeurs('Bastia')");
  assert.deepEqual(photo(app), depart);
  assert.equal(app.ev('sousComposantesCommune.Bastia.Indicateur_Opp4.fibre'), o.fibre);
});

test('un brouillon non validé est abandonné quand on affiche une autre commune', async () => {
  const app = await chargerApp();
  const depart = photo(app);
  let { inputs } = afficherCommune(app, 'Bastia');
  inputs.Indicateur_Opp4__fibre.value = '0';
  app.ev("majSousComposante('Indicateur_Opp4', 'fibre')");
  afficherCommune(app, 'Ajaccio');
  assert.equal(app.ev("brouillonSousComp.commune"), 'Ajaccio');
  inputs = afficherCommune(app, 'Bastia').inputs;
  app.ev("recalculerIndice('Bastia')");                      // Recalculer sans avoir ré-édité : rien ne doit avoir été retenu
  assert.deepEqual(photo(app), depart);
});

test('case à cocher du réseau de bus : h passe de 1 à 0, -1/3 sur Opp3, et seule la commune concernée change', async () => {
  const app = await chargerApp();
  const depart = photo(app);
  const { inputs } = afficherCommune(app, 'Bastia');
  assert.equal(inputs.Indicateur_Opp3__bus.checked, true, 'Bastia a un réseau de bus urbain');
  inputs.Indicateur_Opp3__bus.checked = false;
  app.ev("majSousComposante('Indicateur_Opp3', 'bus')");
  app.ev("recalculerIndice('Bastia')");
  const apres = photo(app);
  assert.ok(proche(apres.ind.Bastia.Indicateur_Opp3, depart.ind.Bastia.Indicateur_Opp3 - 1 / 3, 1e-12));
  assert.ok(apres.indice.Bastia < depart.indice.Bastia);
  assert.deepEqual(Object.keys(depart.indice).filter((c) => c !== 'Bastia' && depart.indice[c] !== apres.indice[c]), []);
});

test('parts d\'emploi : toutes les parts restent liées (somme ≈ 100)', async () => {
  const app = await chargerApp();
  const { inputs, html } = afficherCommune(app, 'Bastia');
  inputs.Indicateur_Vec3__stable.value = '100';
  app.ev("majSousComposante('Indicateur_Vec3', 'stable')");
  const brouillon = app.ev('JSON.parse(JSON.stringify(brouillonSousComp.valeurs.Indicateur_Vec3))');
  assert.ok(proche(somme(brouillon), somme(app.ev('JSON.parse(JSON.stringify(sousComposantesOrigine.Bastia.Indicateur_Vec3))')), 1e-12));
  assert.ok(app.ev('bornesSousComp.Indicateur_Vec3.stable.max') <= 100, "la part d'emploi stable ne dépasse pas 100 %");
  assert.ok(proche(app.ev('SOUS_COMPOSANTES.Indicateur_Vec3.calcul(brouillonSousComp.valeurs.Indicateur_Vec3)'), 1, 1e-12), "100 % d'emploi stable => Vec3 = 1");
});

test("domaine observé : un indicateur recalculé qui dépasserait le maximum corse est plafonné, signalé, et ne déplace aucune autre commune", async () => {
  const app = await chargerApp();
  const max = app.ev("bornesRef.max['Indicateur_Opp3']");
  const sansBus = (c) => !app.ev(`sousComposantesOrigine[${JSON.stringify(c)}].Indicateur_Opp3.bus`);
  // une commune sans bus dont l'Opp3 dépasserait le maximum corse une fois le bus coché (+1/3)
  const candidate = communes.find((c) => sansBus(c) && data[c].Opp3 + 1 / 3 > max + 0.005);
  assert.ok(candidate, 'aucune commune ne permet ce scénario : revoir le test');
  const depart = photo(app);
  const { inputs } = afficherCommune(app, candidate);
  inputs.Indicateur_Opp3__bus.checked = true;
  app.ev("majSousComposante('Indicateur_Opp3', 'bus')");
  assert.match(normaliser(app.elements.get('Indicateur_Opp3_val').innerText), /^100 % · .* · plafonné au maximum corse$/);
  assert.equal(app.elements.get('Indicateur_Opp3_jauge').style.width, '100%');
  app.ev(`recalculerIndice(${JSON.stringify(candidate)})`);
  const apres = photo(app);
  assert.equal(apres.ind[candidate].Indicateur_Opp3, max, 'la valeur est ramenée au maximum corse');
  assert.ok(app.ev(`SOUS_COMPOSANTES.Indicateur_Opp3.calcul(sousComposantesCommune[${JSON.stringify(candidate)}].Indicateur_Opp3)`) > max,
    'les sous-composantes saisies sont gardées telles quelles');
  assert.match(app.elements.get('resultCommune').innerHTML, /plafonné au maximum corse/, 'la mention reste après « Recalculer »');
  const autres = Object.keys(depart.indice).filter((c) => c !== candidate && (depart.indice[c] !== apres.indice[c]
    || JSON.stringify(depart.sc[c]) !== JSON.stringify(apres.sc[c])));
  assert.deepEqual(autres, [], 'la modification ne doit rien changer aux autres communes');
});

test('domaine observé : aucune combinaison extrême de sous-composantes ne sort l\'indicateur de l\'échelle corse (5 indicateurs, toutes les communes)', async () => {
  const app = await chargerApp();
  for (const nom of Object.values(DECOMPOSES)) {
    const b = plat(app.ev(`bornesIndicateur('${nom}')`));
    const comps = plat(app.ev(`bornesSousComp.${nom}`));
    const cles = Object.keys(comps);
    for (let masque = 0; masque < (1 << cles.length); masque++) {        // chaque composante à son minimum ou à son maximum
      const v = Object.fromEntries(cles.map((k, i) => [k, (masque >> i) & 1 ? comps[k].max : comps[k].min]));
      const brut = app.ev(`SOUS_COMPOSANTES.${nom}.calcul(${JSON.stringify(v)})`);
      const borne = app.ev(`bornerIndicateur('${nom}', ${brut})`);
      assert.ok(borne >= b.min && borne <= b.max, `${nom} ${JSON.stringify(v)}`);
      if (brut >= b.min && brut <= b.max) assert.equal(borne, brut, 'une valeur dans l\'échelle n\'est pas modifiée');
    }
  }
});

test('parts d\'emploi bornées : chaque part reste entre son minimum et son maximum corses, total conservé, prorata tant qu\'aucune borne n\'est atteinte (500 tirages)', async () => {
  const app = await chargerApp();
  const alea = prng(7);
  const b = plat(app.ev('bornesSousComp.Indicateur_Vec3'));
  const cles = Object.keys(b);
  for (let i = 0; i < 500; i++) {
    const c = communes[Math.floor(alea() * communes.length)];
    const parts = plat(app.ev(`sousComposantesOrigine[${JSON.stringify(c)}].Indicateur_Vec3`));
    const comp = cles[Math.floor(alea() * cles.length)];
    const cible = b[comp].min + alea() * (b[comp].max - b[comp].min);
    app.ev(`globalThis.__p = ${JSON.stringify(parts)}`);
    app.ev(`redistribuerParts(__p, ${JSON.stringify(comp)}, ${cible}, bornesSousComp.Indicateur_Vec3)`);
    const apres = plat(app.ev('__p'));
    assert.ok(proche(somme(apres), somme(parts), 1e-12), `total ${somme(apres)}`);
    for (const k of cles) assert.ok(apres[k] >= b[k].min - 1e-9 && apres[k] <= b[k].max + 1e-9, `${c} ${k} = ${apres[k]} hors [${b[k].min}, ${b[k].max}]`);
    const autres = cles.filter((k) => k !== comp);
    const libres = autres.filter((k) => apres[k] > b[k].min + 1e-6 && apres[k] < b[k].max - 1e-6);
    if (libres.length === 2 && parts[libres[0]] > 1e-6 && parts[libres[1]] > 1e-6) {
      assert.ok(proche(apres[libres[0]] / apres[libres[1]], parts[libres[0]] / parts[libres[1]], 1e-6), 'proportions gardées');
    }
  }
});

test('parts d\'emploi bornées : Aiti, emploi stable ramené au minimum corse : les chômeurs ne dépassent pas leur maximum corse et Vec3 reste dans l\'échelle', async () => {
  const app = await chargerApp();
  const { inputs } = afficherCommune(app, 'Aiti');
  inputs.Indicateur_Vec3__stable.value = '0';
  app.ev("majSousComposante('Indicateur_Vec3', 'stable')");
  const v = plat(app.ev('brouillonSousComp.valeurs.Indicateur_Vec3'));
  const b = plat(app.ev('bornesSousComp.Indicateur_Vec3'));
  assert.ok(v.chomeur <= b.chomeur.max + 1e-9, `chômeurs ${v.chomeur} > ${b.chomeur.max}`);
  assert.ok(proche(somme(v), 100, 1e-9));
  app.ev("recalculerIndice('Aiti')");
  const vec3 = app.ev("indicateursCommune.Aiti.Indicateur_Vec3");
  assert.ok(vec3 >= app.ev("bornesRef.min['Indicateur_Vec3']") && vec3 <= app.ev("bornesRef.max['Indicateur_Vec3']"));
});
