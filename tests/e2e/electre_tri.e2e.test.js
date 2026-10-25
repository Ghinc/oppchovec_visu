'use strict';
// Onglet ELECTRE TRI dans un vrai navigateur : carte colorée par classe (= référence Python), curseur λ, veto, sens d'Opp2, fiche d'une commune, recalcul quand on modifie une commune.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { test, avecAppli, sauter, lireJson, RACINE } = require('./helpers/contexte');

const params = lireJson('electre_tri_parametres.json');
const reference = JSON.parse(fs.readFileSync(path.join(RACINE, 'tests', 'fixtures', 'electre_tri_reference.json'), 'utf8'));
const communes = reference.communes;
const cle = (lam, veto, opp2) => `lambda=${lam.toFixed(2)};veto=${veto ? '3.0' : 'aucun'};opp2=${opp2 ? 'inverse' : 'normal'}`;

const ouvrir = async (page) => {
  await page.click('.tab-button[data-tab="electretab"]');
  await page.waitForFunction(() => typeof electreCouche !== 'undefined' && electreCouche && electreEtat.noms.length === 360);
};
const classesPage = (page) => page.evaluate(() => ({ noms: electreEtat.noms, pess: electreEtat.pess, opt: electreEtat.opt }));
const comparer = (r, g, msg) => {
  const idx = Object.fromEntries(r.noms.map((n, i) => [n, i]));
  const ecarts = communes.filter((c, i) => r.pess[idx[c]] !== g.pessimiste[i] || r.opt[idx[c]] !== g.optimiste[i]);
  assert.deepEqual(ecarts, [], `${msg} : ${ecarts.length} communes différentes`);
};

test('ELECTRE TRI : l\'onglet s\'ouvre, la carte colore chaque commune selon sa classe (= référence Python), le panneau latéral est masqué', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    assert.ok(await page.locator('aside').isVisible());
    await ouvrir(page);
    assert.ok(!(await page.locator('aside').isVisible()), 'panneau latéral masqué dans l\'onglet');
    const g = reference.grille[cle(0.70, false, false)];
    comparer(await classesPage(page), g, 'classes par défaut (λ = 0,70)');
    // couleur de chaque polygone = couleur de la classe pessimiste
    const couleurs = await page.evaluate(() => { const o = {}; electreCouche.eachLayer((l) => { o[l._electreNom] = l.options.fillColor; }); return o; });
    assert.equal(Object.keys(couleurs).length, 360);
    communes.forEach((c, i) => assert.equal(couleurs[c], params.classes[g.pessimiste[i]].couleur, c));
    // résumé : effectifs par classe et incomparables = référence
    const texte = (await page.locator('#electre-resume').textContent()).replace(/\s+/g, ' ');
    const effectifs = [0, 1, 2, 3].map((h) => g.pessimiste.filter((x) => x === h).length);
    const incomp = g.pessimiste.filter((x, i) => x !== g.optimiste[i]).length;
    assert.ok(texte.includes(`${incomp}`) && texte.includes('incomparables'), texte.slice(0, 300));
    const optimiste = [0, 1, 2, 3].map((h) => g.optimiste.filter((x) => x === h).length);
    for (const [h, n] of effectifs.entries()) {
      const cellules = await page.locator('#electre-resume .electre-table').first().locator('tr').nth(h + 1).locator('td').allTextContents();       // par rang : « En deçà » est contenu dans « Bien en deçà »
      assert.deepEqual(cellules.slice(0, 3).map((x) => x.trim()), [params.classes[h].libelle, String(n), String(optimiste[h])], `ligne ${h}`);
    }
    // légende : 4 classes
    assert.equal(await page.locator('#electre-legende .electre-classe').count(), 4);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : le curseur λ, le veto et le sens d\'Opp2 redonnent les classes de la référence Python', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    const reglerLambda = (lam) => page.$eval('#electre-lambda', (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, lam);
    await reglerLambda(0.6);
    comparer(await classesPage(page), reference.grille[cle(0.60, false, false)], 'λ = 0,60');
    assert.equal((await page.locator('#electre-lambda-val').textContent()).trim(), '0,60');
    await reglerLambda(0.8);
    comparer(await classesPage(page), reference.grille[cle(0.80, false, false)], 'λ = 0,80');
    await reglerLambda(0.7);
    await page.check('#electre-veto');
    comparer(await classesPage(page), reference.grille[cle(0.70, true, false)], 'λ = 0,70 avec veto');
    await page.uncheck('#electre-veto');
    await page.check('#electre-opp2');
    comparer(await classesPage(page), reference.grille[cle(0.70, false, true)], 'λ = 0,70, Opp2 inversé');
    await page.uncheck('#electre-opp2');
    comparer(await classesPage(page), reference.grille[cle(0.70, false, false)], 'retour aux réglages par défaut');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : fiche d\'une commune (classes, crédibilité face à chaque profil, 10 indicateurs) et cartes de l\'écart et de la stabilité', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    await page.evaluate(() => electreSelectionner('Ajaccio'));
    const fiche = page.locator('#electre-fiche');
    const texte = (await fiche.textContent()).replace(/\s+/g, ' ');
    for (const mot of ['Ajaccio', 'Règle pessimiste', 'règle optimiste', 'Q1', 'Médiane', 'Q3', 'Opp1', 'Vec4', 'Indice actuel']) assert.ok(texte.includes(mot), `« ${mot} » absent : ${texte.slice(0, 200)}`);
    assert.equal(await fiche.locator('table').first().locator('tr').count(), 4, '3 profils + en-tête');
    assert.equal(await fiche.locator('table').nth(1).locator('tr').count(), 11, '10 indicateurs + en-tête');
    // la classe affichée est celle du calcul
    const i = communes.indexOf('Ajaccio'), g = reference.grille[cle(0.70, false, false)];
    assert.ok(texte.includes(params.classes[g.pessimiste[i]].court), 'classe pessimiste affichée');
    // la commune sélectionnée est entourée en rouge
    assert.equal(await page.evaluate(() => { let c; electreCouche.eachLayer((l) => { if (l._electreNom === 'Ajaccio') c = l.options.color; }); return c; }), '#d00000');
    // stabilité : calculée en arrière-plan (400 tirages), affichée dans la fiche
    await page.waitForFunction(() => electreEtat.stab && electreEtat.stab.length === 360, null, { timeout: 20000 });
    assert.ok((await fiche.textContent()).includes('Stabilité de la classe'));
    // cartes « écart entre les deux règles » et « stabilité » : couleurs cohérentes avec les calculs
    await page.selectOption('#electre-carte', 'incomparable');
    const coul = await page.evaluate(() => { const o = {}; electreCouche.eachLayer((l) => { o[l._electreNom] = l.options.fillColor; }); return o; });
    communes.forEach((c, k) => {
      const ecart = Math.min(2, g.optimiste[k] - g.pessimiste[k]);
      assert.equal(coul[c], ['#e5e5e5', '#9e9ac8', '#54278f'][ecart], c);
    });
    await page.selectOption('#electre-carte', 'stabilite');
    assert.equal(await page.locator('#electre-legende .electre-classe').count(), 4);
    const nbCouleurs = await page.evaluate(() => { const s = new Set(); electreCouche.eachLayer((l) => s.add(l.options.fillColor)); return s.size; });
    assert.ok(nbCouleurs >= 2, 'plusieurs niveaux de stabilité');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : l\'onglet suit les indicateurs de l\'appli (modifier une commune change sa classe) ; bandeau à l\'échelle EPCI', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    const avant = await page.evaluate(() => electreEtat.pess[electreEtat.noms.indexOf('Ajaccio')]);
    // tous les indicateurs d'Ajaccio très au-dessus du troisième quartile national : classe la plus haute dès que l'appli recalcule
    await page.evaluate(() => { for (const k of Object.keys(indicateursCommune.Ajaccio)) indicateursCommune.Ajaccio[k] = 1e9; recalculerCarteOppChoVec(); });
    const apres = await page.evaluate(() => electreEtat.pess[electreEtat.noms.indexOf('Ajaccio')]);
    assert.equal(apres, 3);
    assert.notEqual(avant, apres);
    const couleur = await page.evaluate(() => { let c; electreCouche.eachLayer((l) => { if (l._electreNom === 'Ajaccio') c = l.options.fillColor; }); return c; });
    assert.equal(couleur, params.classes[3].couleur, 'la carte suit');
    // retour aux valeurs d'origine
    await page.evaluate(() => { indicateursCommune = structuredClone(indicateursOrigine); recalculerCarteOppChoVec(); });
    assert.equal(await page.evaluate(() => electreEtat.pess[electreEtat.noms.indexOf('Ajaccio')]), avant);
    // échelle EPCI : bandeau, pas de contenu
    await page.check('#echelle-epci-case');
    await page.waitForFunction(() => echelleEstEPCI());
    await page.click('.tab-button[data-tab="oppchovectab"]');
    await page.click('.tab-button[data-tab="electretab"]');
    assert.ok(await page.locator('#electretab .epci-indisponible').isVisible(), 'bandeau à l\'échelle EPCI');
    assert.ok(!(await page.locator('#map-electre').isVisible()), 'la carte communale est masquée');
    await page.uncheck('#echelle-epci-case');
    assert.ok(await page.locator('#map-electre').isVisible(), 'la carte revient avec les communes');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});
