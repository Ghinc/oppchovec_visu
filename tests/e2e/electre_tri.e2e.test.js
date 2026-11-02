'use strict';
// Onglet ELECTRE TRI dans un vrai navigateur : carte colorée par classe (= référence Python), message simple Corse / France, réglages repliés (λ, veto),
// fiche d'une commune lisible d'un coup d'œil (échelle avec fourchette, points forts et faibles, jauges), recalcul quand on modifie une commune.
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

test('ELECTRE TRI : l\'onglet s\'ouvre, la carte colore chaque commune selon sa classe (= référence Python), le message Corse / France est clair, le panneau latéral est masqué', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    assert.ok(await page.locator('aside').isVisible());
    await ouvrir(page);
    assert.ok(!(await page.locator('aside').isVisible()), 'panneau latéral masqué dans l\'onglet');
    const g = reference.grille[cle(0.70, false, false)];
    comparer(await classesPage(page), g, 'classes par défaut (λ = 0,70)');
    // couleur de chaque polygone = couleur de la classe de la vue prudente
    const couleurs = await page.evaluate(() => { const o = {}; electreCouche.eachLayer((l) => { o[l._electreNom] = l.options.fillColor; }); return o; });
    assert.equal(Object.keys(couleurs).length, 360);
    communes.forEach((c, i) => assert.equal(couleurs[c], params.classes[g.pessimiste[i]].couleur, c));
    // barres : Corse (effectifs de la vue prudente) puis France ; 4 segments chacune
    const barres = page.locator('#electre-resume .electre-barre-ligne');
    assert.equal(await barres.count(), 2, 'une barre pour la Corse, une pour la France');
    const effectifs = [0, 1, 2, 3].map((h) => g.pessimiste.filter((x) => x === h).length);
    const nCorse = await barres.nth(0).locator('.electre-segment').evaluateAll((s) => s.map((x) => Number(x.dataset.n)));
    assert.deepEqual(nCorse, effectifs, 'effectifs de la barre Corse = référence Python');
    assert.equal(await barres.nth(1).locator('.electre-segment').count(), 4);
    const largeurs = await barres.nth(1).locator('.electre-segment').evaluateAll((s) => s.map((x) => parseFloat(x.style.width)));
    assert.ok(Math.abs(largeurs.reduce((a, b) => a + b, 0) - 100) < 0.5, `la barre de la France somme à 100 % : ${largeurs}`);
    // trois phrases en tête : classe la plus basse, niveau national, profil contrasté
    const lead = (await page.locator('#electre-resume .electre-lead').textContent()).replace(/\s+/g, ' ');
    const incomp = g.pessimiste.filter((x, i) => x !== g.optimiste[i]).length;
    assert.ok(lead.includes(`${incomp} communes ont un profil contrasté`), lead);
    assert.ok(lead.includes('contre 18 % des communes françaises'), lead);
    assert.equal(await page.locator('#electre-resume .electre-lead li').count(), 3);
    // explications techniques repliées
    assert.ok(!(await page.locator('#electre-resume .electre-plus > div').first().isVisible()), 'le détail est replié');
    assert.equal(await page.locator('#electre-legende .electre-classe').count(), 4);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : les réglages (λ, veto, sens d\'Opp2) sont repliés et redonnent les classes de la référence Python', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    assert.ok(!(await page.locator('#electre-lambda').isVisible()), 'réglages repliés par défaut');
    await page.click('.electre-reglages > summary');
    assert.ok(await page.locator('#electre-lambda').isVisible(), 'réglages dépliés');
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
    comparer(await classesPage(page), reference.grille[cle(0.70, false, false)], 'retour aux réglages par défaut');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : fiche d\'une commune (échelle avec fourchette, points forts et faibles, 10 jauges, calcul replié) et cartes « profil contrasté » et « fiabilité »', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    const g = reference.grille[cle(0.70, false, false)];
    await page.evaluate(() => electreSelectionner('Ajaccio'));
    const fiche = page.locator('#electre-fiche');
    const texte = (await fiche.textContent()).replace(/\s+/g, ' ');
    for (const mot of ['Ajaccio', 'vue prudente', 'vue favorable', 'Points forts', 'Points faibles', 'Fiabilité', 'Voir le calcul']) assert.ok(texte.includes(mot), `« ${mot} » absent : ${texte.slice(0, 200)}`);
    // échelle : la fourchette va de la vue prudente à la vue favorable de la référence
    const i = communes.indexOf('Ajaccio');
    const dedans = await fiche.locator('.electre-marche.dedans .electre-marche-nom').allTextContents();
    assert.deepEqual(dedans, params.classes.slice(g.pessimiste[i], g.optimiste[i] + 1).map((c) => c.court));
    assert.ok(g.pessimiste[i] !== g.optimiste[i], 'Ajaccio est une commune à profil contrasté');
    assert.ok((await fiche.locator('.electre-verdict').textContent()).includes('profil contrasté'));
    // 10 jauges (une par indicateur) et des points forts / faibles en mots simples
    assert.equal(await fiche.locator('.electre-ligne-jauge').count(), 10);
    for (const nom of ['Éducation', 'Revenu', 'Services', 'Logement']) assert.ok(texte.includes(nom), nom);
    assert.ok(!texte.includes('Indicateur_'), 'pas de code interne');
    const forts = await fiche.locator('.electre-pt.fort').allTextContents(), faibles = await fiche.locator('.electre-pt.faible').allTextContents();
    assert.ok(forts.length >= 1 && faibles.length >= 1, `forts : ${forts} ; faibles : ${faibles}`);
    // le calcul est replié ; une fois déplié : 3 profils + 10 indicateurs
    assert.ok(!(await fiche.locator('.electre-calcul table').first().isVisible()), 'calcul replié');
    await fiche.locator('.electre-calcul > summary').click();
    assert.equal(await fiche.locator('.electre-calcul table').first().locator('tr').count(), 4, '3 profils + en-tête');
    assert.equal(await fiche.locator('.electre-calcul table').nth(1).locator('tr').count(), 11, '10 indicateurs + en-tête');
    // la commune sélectionnée est entourée en rouge
    assert.equal(await page.evaluate(() => { let c; electreCouche.eachLayer((l) => { if (l._electreNom === 'Ajaccio') c = l.options.color; }); return c; }), '#d00000');
    // fiabilité : calculée en arrière-plan (400 tirages), affichée en mots
    await page.waitForFunction(() => electreEtat.stab && electreEtat.stab.length === 360, null, { timeout: 20000 });
    assert.ok(/Fiabilité du classement : (très bonne|bonne|moyenne|fragile)/.test((await fiche.textContent()).replace(/\s+/g, ' ')));
    assert.ok(await fiche.locator('.electre-calcul').evaluate((d) => d.open), 'le bloc déplié reste ouvert quand la fiche est redessinée');
    // cartes « profil contrasté » et « fiabilité » : couleurs cohérentes avec les calculs
    await page.selectOption('#electre-carte', 'incomparable');
    const coul = await page.evaluate(() => { const o = {}; electreCouche.eachLayer((l) => { o[l._electreNom] = l.options.fillColor; }); return o; });
    communes.forEach((c, k) => {
      const ecart = Math.min(2, g.optimiste[k] - g.pessimiste[k]);
      assert.equal(coul[c], ['#e5e5e5', '#9e9ac8', '#54278f'][ecart], c);
    });
    await page.selectOption('#electre-carte', 'stabilite');
    assert.equal(await page.locator('#electre-legende .electre-classe').count(), 4);
    const nbCouleurs = await page.evaluate(() => { const s = new Set(); electreCouche.eachLayer((l) => s.add(l.options.fillColor)); return s.size; });
    assert.ok(nbCouleurs >= 2, 'plusieurs niveaux de fiabilité');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : une commune sans ambiguïté affiche « classe sûre » ; avant tout clic, une invitation à cliquer', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    assert.ok((await page.locator('#electre-fiche .electre-invite').textContent()).includes('Cliquez sur une commune'));
    const g = reference.grille[cle(0.70, false, false)];
    const k = communes.findIndex((c, i) => g.pessimiste[i] === g.optimiste[i] && g.pessimiste[i] >= 1);
    assert.ok(k >= 0, 'il existe une commune sans ambiguïté en classe 2 ou plus');
    await page.evaluate((nom) => electreSelectionner(nom), communes[k]);
    const verdict = (await page.locator('#electre-fiche .electre-verdict').textContent()).trim();
    assert.ok(verdict.startsWith('Classe sûre'), verdict);
    assert.ok(verdict.includes(params.classes[g.pessimiste[k]].libelle), verdict);
    assert.equal(await page.locator('#electre-fiche .electre-marche.dedans').count(), 1, 'une seule marche pleine');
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

test('ELECTRE TRI : encart « Comment c’est calculé ? » affiché au départ, masquable et réaffichable, sans toucher à la carte', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    const corps = page.locator('#electre-explication ol');
    assert.ok(await corps.isVisible(), 'visible au départ');
    const texte = await corps.innerText();
    for (const mot of ['premier quartile', 'médiane', 'troisième quartile', 'Vue prudente', 'Vue favorable', 'λ', 'tiers']) assert.ok(texte.includes(mot), mot);
    const avant = await classesPage(page);
    await page.click('#electre-explication > summary');
    assert.ok(!(await corps.isVisible()), 'masqué après un clic');
    await page.click('#electre-explication > summary');
    assert.ok(await corps.isVisible(), 'réaffiché après un second clic');
    assert.deepEqual(await classesPage(page), avant, 'le calcul des classes n’est pas modifié');
    assert.ok(await page.locator('#map-electre').isVisible() && (await page.locator('#map-electre').boundingBox()).height > 150, 'la carte garde de la place');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});
