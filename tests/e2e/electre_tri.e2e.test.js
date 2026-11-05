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
const BETTI = ['cho1_seul', 'p20_50_80'].flatMap((b) => ['betti_corse', 'betti_france', 'betti_france_p1p99'].map((p) => `${b}_${p}`));
// six configurations « Opp3 : usage / arrêt » (analyse de sensibilité)
const OPP3 = ['usage', 'arret', 'offre', 'offre_1km'].flatMap((v) => ['egaux', 'betti_corse', 'betti_france_p1p99'].map((p) => `p20_50_80_${v}${p === 'egaux' ? '' : `_${p}`}`));
const DEFAUT = params.configuration_defaut, LAM = params.configurations[DEFAUT].lambda.defaut;
// clé du jeu de la référence : les jeux de la version précédente (quartiles_bruts) n'ont pas de préfixe « config= »
const cle = (lam, veto, opp2, config = DEFAUT) => `${config === 'quartiles_bruts' ? '' : `config=${config};`}lambda=${lam.toFixed(2)};veto=${veto ? '3.0' : 'aucun'};opp2=${opp2 ? 'inverse' : 'normal'}`;
const lam2 = (x) => x.toFixed(2).replace('.', ',');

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
    const g = reference.grille[cle(LAM, false, false)];
    comparer(await classesPage(page), g, `classes par défaut (configuration ${DEFAUT}, λ = ${lam2(LAM)})`);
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
    const partFrance = Math.round(params.configurations[DEFAUT].calibrage_france.resultats.find((r) => r.lambda === LAM).pessimiste[0]);
    assert.ok(lead.includes(`contre ${partFrance} % des communes françaises`), lead);
    assert.equal(await page.locator('#electre-resume .electre-lead li').count(), 3);
    // explications techniques repliées
    assert.ok(!(await page.locator('#electre-resume .electre-plus > div').first().isVisible()), 'le détail est replié');
    assert.equal(await page.locator('#electre-legende .electre-classe').count(), 4);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : les réglages (λ, veto) sont repliés et redonnent les classes de la référence Python', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    assert.ok(!(await page.locator('#electre-lambda').isVisible()), 'réglages repliés par défaut');
    await page.click('.electre-reglages > summary');
    assert.ok(await page.locator('#electre-lambda').isVisible(), 'réglages dépliés');
    assert.equal((await page.locator('#electre-lambda-val').textContent()).trim(), lam2(LAM), 'λ par défaut de la configuration');
    const reglerLambda = (lam) => page.$eval('#electre-lambda', (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, lam);
    await reglerLambda(0.6);
    comparer(await classesPage(page), reference.grille[cle(0.60, false, false)], 'λ = 0,60');
    assert.equal((await page.locator('#electre-lambda-val').textContent()).trim(), '0,60');
    await reglerLambda(0.8);
    comparer(await classesPage(page), reference.grille[cle(0.80, false, false)], 'λ = 0,80');
    await reglerLambda(LAM);
    await page.check('#electre-veto');
    comparer(await classesPage(page), reference.grille[cle(LAM, true, false)], `λ = ${lam2(LAM)} avec veto`);
    await page.uncheck('#electre-veto');
    comparer(await classesPage(page), reference.grille[cle(LAM, false, false)], 'retour aux réglages par défaut');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : le choix de la configuration (celle du rapport par défaut, les autres en analyses de sensibilité) redonne les classes de la référence Python', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    await page.click('.electre-reglages > summary');
    assert.deepEqual(await page.locator('#electre-config option').evaluateAll((o) => o.map((x) => x.value)),
      ['v2', 'quartiles_bruts', 'cho1_haut_seul', 'cho1_seul', 'p20_50_80', 'p10_50_90', 'p20_50_80_hybride', 'p10_50_90_hybride', ...BETTI, ...OPP3]);
    const libelles = await page.locator('#electre-config option').evaluateAll((o) => o.map((x) => x.textContent));
    for (const c of OPP3) assert.ok(libelles[Object.keys(params.configurations).indexOf(c)].includes(c.includes('_usage') ? 'Opp3 : usage' : c.includes('_offre_1km') ? 'Opp3 : offre de transport (1 km' : c.includes('_offre') ? 'Opp3 : offre de transport (500 m)' : 'Opp3 : arrêt (analyse de sensibilité)'), `libellé de ${c}`);
    assert.equal(await page.locator('#electre-config').inputValue(), DEFAUT, 'la configuration par défaut est celle du rapport');
    for (const config of ['quartiles_bruts', 'cho1_haut_seul', 'cho1_seul', 'p20_50_80', 'p10_50_90', 'p20_50_80_hybride', 'p10_50_90_hybride', ...BETTI, ...OPP3, 'v2']) {
      await page.selectOption('#electre-config', config);
      const lam = params.configurations[config].lambda.defaut;
      assert.equal((await page.locator('#electre-lambda-val').textContent()).trim(), lam2(lam), `${config} : λ par défaut`);
      assert.equal(Number(await page.locator('#electre-lambda').inputValue()), lam);
      comparer(await classesPage(page), reference.grille[cle(lam, false, false, config)], `${config} au λ par défaut`);
      // et avec un autre λ et le veto
      await page.$eval('#electre-lambda', (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, 0.6);
      comparer(await classesPage(page), reference.grille[cle(0.60, false, false, config)], `${config}, λ = 0,60`);
      await page.check('#electre-veto');
      comparer(await classesPage(page), reference.grille[cle(0.60, true, false, config)], `${config}, λ = 0,60 avec veto`);
      await page.uncheck('#electre-veto');
    }
    // configuration « betti » : la fiche d'une commune affiche les poids de la configuration (poids de Betti de la France, partagés à égalité dans la dimension)
    await page.selectOption('#electre-config', 'p20_50_80_betti_france');
    await page.evaluate(() => electreSelectionner('Ajaccio'));
    const fiche = ((await page.locator('#electre-fiche').textContent()) || '').replace(/\s+/g, ' ');
    const w = params.configurations.p20_50_80_betti_france.poids;
    for (const k of ['Opp1', 'Cho1', 'Vec1']) {
      const txt = `${(100 * w[k]).toLocaleString('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;
      assert.ok(fiche.includes(txt), `poids de ${k} (${txt}) absent de la fiche`);
    }
    // configurations « Opp3 » : l'onglet voit l'Opp3 de la variante (Opp3 de l'appli + décalage) ; l'Opp3 de l'appli et l'indice ne changent pas
    const opp3Appli = await page.evaluate(() => Number(indicateursCommune.Ajaccio.Indicateur_Opp3));
    const indiceAvant = await page.evaluate(() => indiceFinale.Ajaccio);
    for (const [config, delta] of [['p20_50_80_usage', params.configurations.p20_50_80_usage.opp3.delta.Ajaccio ?? 0], ['p20_50_80_arret_betti_corse', params.configurations.p20_50_80_arret_betti_corse.opp3.delta.Ajaccio ?? 0], ['p20_50_80', 0]]) {
      await page.selectOption('#electre-config', config);
      assert.equal(await page.evaluate(() => electreValeurs('Ajaccio')[2]), opp3Appli + delta, `${config} : Opp3 d'Ajaccio vu par l'onglet`);
      assert.equal(await page.evaluate(() => Number(indicateursCommune.Ajaccio.Indicateur_Opp3)), opp3Appli, 'Opp3 de l\'appli inchangé');
    }
    assert.equal(await page.evaluate(() => indiceFinale.Ajaccio), indiceAvant, 'indice de l\'appli inchangé');
    assert.equal(await page.locator('#electre-config').inputValue(), 'p20_50_80');
    // version précédente : on retrouve ses effectifs de la Corse
    await page.selectOption('#electre-config', 'quartiles_bruts');
    const g = reference.grille['lambda=0.70;veto=aucun;opp2=normal'];
    const nCorse = await page.locator('#electre-resume .electre-barre-ligne').nth(0).locator('.electre-segment').evaluateAll((s) => s.map((x) => Number(x.dataset.n)));
    assert.deepEqual(nCorse, [0, 1, 2, 3].map((h) => g.pessimiste.filter((x) => x === h).length));
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('ELECTRE TRI : fiche d\'une commune (échelle avec fourchette, points forts et faibles, 10 jauges, calcul replié) et cartes « profil contrasté » et « fiabilité »', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await ouvrir(page);
    const g = reference.grille[cle(LAM, false, false)];
    const k0 = communes.findIndex((c, i) => g.pessimiste[i] !== g.optimiste[i]), nom = communes[k0];
    assert.ok(k0 >= 0, 'il existe une commune à profil contrasté');
    await page.evaluate((n) => electreSelectionner(n), nom);
    const fiche = page.locator('#electre-fiche');
    const texte = (await fiche.textContent()).replace(/\s+/g, ' ');
    for (const mot of [nom, 'vue prudente', 'vue favorable', 'Points forts', 'Points faibles', 'Fiabilité', 'Voir le calcul']) assert.ok(texte.includes(mot), `« ${mot} » absent : ${texte.slice(0, 200)}`);
    // échelle : la fourchette va de la vue prudente à la vue favorable de la référence
    const i = k0;
    const dedans = await fiche.locator('.electre-marche.dedans .electre-marche-nom').allTextContents();
    assert.deepEqual(dedans, params.classes.slice(g.pessimiste[i], g.optimiste[i] + 1).map((c) => c.court));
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
    assert.equal(await fiche.locator('.electre-calcul table.electre-seuils').locator('tr').count(), 11, 'seuils q / p de chaque profil : 10 indicateurs + en-tête');
    assert.ok((await fiche.locator('.electre-calcul table.electre-seuils').textContent()).includes('Quartiers prioritaires'));
    // la commune sélectionnée est entourée en rouge
    assert.equal(await page.evaluate((n) => { let c; electreCouche.eachLayer((l) => { if (l._electreNom === n) c = l.options.color; }); return c; }, nom), '#d00000');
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
    const g = reference.grille[cle(LAM, false, false)];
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
    for (const mot of ['percentile 20', 'médiane', 'percentile 80', 'Betti', '0,65 par défaut', 'Vue prudente', 'Vue favorable', 'λ']) assert.ok(texte.includes(mot), mot);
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
