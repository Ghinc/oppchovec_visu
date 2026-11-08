'use strict';
// Onglet Évolution (2016 → 2021) : trois cartes, mêmes seuils pour les deux années, fiche commune, changement de variable.
const assert = require('node:assert/strict');
const { test, avecAppli, sauter, lireJson, communes, classeDe } = require('./helpers/contexte');

const d = lireJson('serie_temporelle.json');

test('Évolution : panneau latéral masqué dans l\'onglet, restauré ailleurs ; texte d\'introduction en infobulle', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    assert.ok(await page.locator('aside').isVisible(), 'panneau visible au départ');
    const largeurAvant = await page.evaluate(() => document.querySelector('main').getBoundingClientRect().width);
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation);
    assert.ok(!(await page.locator('aside').isVisible()), 'panneau masqué dans Évolution');
    await page.waitForTimeout(400);
    const largeurApres = await page.evaluate(() => document.querySelector('main').getBoundingClientRect().width);
    assert.ok(largeurApres > largeurAvant + 100, `cartes plus larges : ${largeurAvant} -> ${largeurApres}`);
    // la carte de gauche remplit bien son conteneur
    const carte = await page.evaluate(() => { const c = document.getElementById('map-evolution-a0'); return [c.getBoundingClientRect().width, c.querySelector('.leaflet-pane') ? c.clientWidth : 0]; });
    assert.ok(carte[0] > 300 && carte[1] > 300, `carte a0 : ${carte}`);
    // texte d'introduction : caché, visible au survol de l'icône
    assert.ok(!(await page.locator('.evolution-info-texte').isVisible()), 'infobulle cachée au repos');
    await page.hover('.evolution-info');
    assert.ok(await page.locator('.evolution-info-texte').isVisible(), 'infobulle visible au survol');
    assert.ok((await page.locator('.evolution-info-texte').innerText()).includes('10 indicateurs sur 10'));
    await page.mouse.move(5, 400);
    // retour à un autre onglet : le panneau revient
    await page.click('.tab-button[data-tab="oppchovectab"]');
    assert.ok(await page.locator('aside').isVisible(), 'panneau restauré hors Évolution');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('Évolution : résumé repliable (bouton, clic extérieur, Échap) et loupe qui agrandit une carte', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    const largeurs = () => page.evaluate(() => ['a0', 'a1', 'variation'].map((t) => document.querySelector(`.evolution-carte[data-carte="${t}"]`).getBoundingClientRect().width));
    // résumé : fermé, ouvert, refermé par clic extérieur, rouvert puis fermé par Échap
    assert.ok(!(await page.locator('#evolution-resume').isVisible()));
    await page.click('#evolution-bouton-resume');
    assert.ok(await page.locator('#evolution-resume').isVisible());
    await page.mouse.click(400, 500);
    assert.ok(!(await page.locator('#evolution-resume').isVisible()), 'clic extérieur');
    await page.click('#evolution-bouton-resume');
    await page.keyboard.press('Escape');
    assert.ok(!(await page.locator('#evolution-resume').isVisible()), 'Échap');

    // loupe sur la carte de 2021 : elle devient la plus grande, les deux autres rétrécissent
    const [l0, l1, lv] = await largeurs();
    assert.ok(Math.abs(l0 - l1) < 5 && Math.abs(l1 - lv) < 5, 'trois cartes égales au départ');
    await page.click('.evolution-loupe[data-carte="a1"]');
    await page.waitForTimeout(400);
    const [g0, g1, gv] = await largeurs();
    assert.ok(g1 > 2 * g0 && g1 > 2 * gv, `carte agrandie : ${[g0, g1, gv]}`);
    assert.ok(g0 > 100 && gv > 100, 'les autres cartes restent visibles');
    // chaque carte garde un cadrage de la Corse entière (360 communes visibles dans la vue)
    const visibles = await page.evaluate(() => Object.fromEntries(Object.entries(evolutionCartes).map(([t, c]) => [t, c.getBounds().contains(evolutionCouches[t].getBounds())])));
    assert.deepEqual(visibles, { a0: true, a1: true, variation: true });
    // un clic sur une commune de la grande carte donne la fiche
    await page.evaluate(() => evolutionFiche('Bastia'));
    assert.ok((await page.locator('#evolution-fiche').innerText()).includes('Bastia'));
    // on peut agrandir une autre carte directement, puis revenir aux trois
    await page.click('.evolution-loupe[data-carte="variation"]');
    await page.waitForTimeout(300);
    const [h0, h1, hv] = await largeurs();
    assert.ok(hv > 2 * h0 && hv > 2 * h1, `autre carte agrandie : ${[h0, h1, hv]}`);
    await page.click('.evolution-loupe[data-carte="variation"]');
    await page.waitForTimeout(300);
    const [r0, r1, rv] = await largeurs();
    assert.ok(Math.abs(r0 - r1) < 5 && Math.abs(r1 - rv) < 5, `retour aux trois cartes : ${[r0, r1, rv]}`);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('Évolution : détail du calcul au clic sur un score (dimensions puis indicateurs), conservé d\'une commune à l\'autre', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    await page.evaluate(() => evolutionFiche('Bastia'));
    assert.equal(await page.locator('.evolution-detail').count(), 0, 'aucun détail au départ');
    const texte = async () => (await page.locator('#evolution-fiche').textContent()).replace(/\s+/g, ' ');     // textContent : les en-têtes sont affichés en majuscules par le CSS
    assert.ok((await texte()).includes('proxy'), 'Cho2 annoncé comme proxy du droit de vote');
    // indice : trois dimensions avec poids et contributions
    await page.click('.evolution-ligne-score[data-variable="OppChoVec"]');
    let t = await texte();
    for (const mot of ['Somme S', 'Indice brut', 'Contribution à ΔS', 'Opportunités (Opp)', 'Choix (Cho)', 'Vécu (Vec)', '▲']) assert.ok(t.includes(mot), mot);
    const det = await page.evaluate(() => evolutionDetails(evolutionDonnees, 'Bastia'));
    const cho = det.dimensions.find((x) => x.nom === 'Cho');
    assert.ok(t.includes(cho.poids.toFixed(3).replace('.', ',')), 'poids p_k affiché');
    // dimension Vec : ses trois indicateurs, normalisés, avec leur contribution
    await page.click('.evolution-ligne-score[data-variable="Vec"]');
    t = await texte();
    for (const mot of ['Vec1 · revenu fiscal moyen', 'Vec2 · logement', 'Vec3 · stabilité', 'Contribution (points)', 'Normalisé 2016']) assert.ok(t.includes(mot), mot);
    assert.equal(await page.locator('.evolution-detail').count(), 2);
    // indicateur brut : lignes cliquables avec leurs composantes
    await page.click('.evolution-ligne-score[data-variable="Opp1"]');
    t = await texte();
    for (const mot of ['Niveau 1 · aucun diplôme', 'Niveau 4 · enseignement supérieur', 'somme des contributions']) assert.ok(t.includes(mot), mot);
    await page.click('.evolution-ligne-score[data-variable="Vec3"]');
    t = await texte();
    for (const mot of ['Chômeurs (15-64 ans)', 'CDI et non-salariés']) assert.ok(t.includes(mot), mot);
    await page.click('.evolution-ligne-score[data-variable="Cho2"]');
    t = await texte();
    for (const mot of ['Personnes de 16 ans et plus', 'Français de 18 ans et plus (estimés)']) assert.ok(t.includes(mot), mot);
    for (const k of ['Opp1', 'Vec3', 'Cho2']) await page.click(`.evolution-ligne-score[data-variable="${k}"]`);
    assert.equal(await page.locator('.evolution-detail').count(), 2, 'seuls les deux scores restent ouverts');
    // le détail reste ouvert quand on change de commune ; un second clic le referme
    await page.evaluate(() => evolutionFiche('Ajaccio'));
    assert.equal(await page.locator('.evolution-detail').count(), 2);
    assert.ok((await texte()).includes('Ajaccio'));
    await page.click('.evolution-ligne-score[data-variable="Vec"]');
    await page.click('.evolution-ligne-score[data-variable="OppChoVec"]');
    assert.equal(await page.locator('.evolution-detail').count(), 0);
    assert.deepEqual(nouvellesErreurs().filter((e) => !/404/.test(e)), []);
  });
});

test('Évolution : 3 cartes de 360 communes aux bonnes couleurs, fiche au clic, changement de variable', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    const palette = await page.evaluate(() => colorsJenks);
    const couleurs = (type) => page.evaluate((t) => { const o = {}; evolutionCouches[t].eachLayer((l) => { o[l._evolutionNom] = l.options.fillColor; }); return o; }, type);
    const c0 = await couleurs('a0'); const c1 = await couleurs('a1'); const cv = await couleurs('variation');
    for (const c of [c0, c1, cv]) assert.equal(Object.keys(c).length, communes.length);
    // couleur = classe de Jenks de la valeur (mêmes seuils pour les deux années)
    for (const nom of communes) {
      const s = d.seuils_jenks.OppChoVec;
      assert.equal(c0[nom], palette[classeDe(d.communes[nom]['2016'].scores_0_10.OppChoVec, [0, ...s, 10])], `2016 ${nom}`);
      assert.equal(c1[nom], palette[classeDe(d.communes[nom]['2021'].scores_0_10.OppChoVec, [0, ...s, 10])], `2021 ${nom}`);
    }
    const variation = (nom, v) => d.communes[nom]['2021'].scores_0_10[v] - d.communes[nom]['2016'].scores_0_10[v];
    // carte d'évolution : classes de Jenks des variations ; la classe qui contient 0 est blanche
    const sv = d.seuils_jenks_variation.OppChoVec;
    const zero = classeDe(0, [0, ...sv, 10]);
    const couleursVar = await page.evaluate((s) => evolutionCouleursVariation(s), sv);
    assert.equal(couleursVar[zero], '#f0f0f0');
    for (const nom of communes) assert.equal(cv[nom], couleursVar[classeDe(variation(nom, 'OppChoVec'), [-99, ...sv, 99])], `variation ${nom}`);
    // la légende donne les 5 classes avec leurs bornes
    const leg = (await page.locator('#evolution-legende-variation').innerText()).replace(/\s+/g, ' ');
    assert.ok(leg.includes('Jenks') && leg.includes('(contient 0)'), leg);
    for (const x of sv) assert.ok(leg.includes(Math.abs(x).toFixed(2).replace('.', ',')), `${x} dans « ${leg} »`);

    // résumé affiché = moyennes du fichier
    const moy = (a, v) => communes.reduce((s, n) => s + d.communes[n][a].scores_0_10[v], 0) / 360;
    assert.ok(!(await page.locator('#evolution-resume').isVisible()), 'résumé replié au départ');
    await page.click('#evolution-bouton-resume');
    assert.ok(await page.locator('#evolution-resume').isVisible(), 'résumé ouvert par le bouton');
    const resume = (await page.locator('#evolution-resume').innerText()).replace(/\s+/g, ' ');
    assert.ok(resume.includes(moy('2016', 'OppChoVec').toFixed(2).replace('.', ',')), resume);
    assert.ok(resume.includes(moy('2021', 'OppChoVec').toFixed(2).replace('.', ',')), resume);

    // fiche au clic
    await page.evaluate(() => evolutionFiche('Bastia'));
    const fiche = (await page.locator('#evolution-fiche').innerText()).replace(/\s+/g, ' ');
    assert.ok(fiche.includes('Bastia'));
    assert.ok(fiche.includes(d.communes.Bastia['2016'].scores_0_10.OppChoVec.toFixed(2).replace('.', ',')));
    assert.ok(fiche.includes(d.communes.Bastia['2021'].scores_0_10.OppChoVec.toFixed(2).replace('.', ',')));

    // autre variable : les couleurs des cartes changent et suivent les seuils de cette variable
    await page.selectOption('#evolution-variable', 'Vec');
    const v1 = await couleurs('a1');
    assert.notDeepEqual(v1, c1);
    for (const nom of communes.slice(0, 60)) {
      assert.equal(v1[nom], palette[classeDe(d.communes[nom]['2021'].scores_0_10.Vec, [0, ...d.seuils_jenks.Vec, 10])], nom);
    }
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('Évolution : grisage des communes de moins de 100 habitants, avertissement dans la fiche, variante Opp3 robuste', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    const remplissage = (nom) => page.evaluate((n) => { let c; evolutionCouches.variation.eachLayer((l) => { if (l._evolutionNom === n) c = l.options.fillColor; }); return c; }, nom);
    const couleurNormale = await remplissage('Piazzali');
    assert.notEqual(couleurNormale, '#d9d9d9');

    // grisage : les communes de moins de 100 habitants sont grises, les autres inchangées
    await page.check('#evolution-griser');
    assert.equal(await remplissage('Piazzali'), '#d9d9d9');
    const bastiaAvant = await remplissage('Bastia');
    assert.notEqual(bastiaAvant, '#d9d9d9');
    const nbGrises = await page.evaluate(() => { let n = 0; evolutionCouches.a1.eachLayer((l) => { if (l.options.fillColor === '#d9d9d9') n++; }); return n; });
    assert.equal(nbGrises, await page.evaluate(() => Object.keys(evolutionDonnees.communes).filter((c) => evolutionHabitants(evolutionDonnees, c) < EVOLUTION_SEUIL_FIABLE).length));
    await page.uncheck('#evolution-griser');
    assert.equal(await remplissage('Piazzali'), couleurNormale);

    // avertissement dans la fiche d'une petite commune, pas dans celle d'une grande
    await page.evaluate(() => evolutionFiche('Piazzali'));
    assert.ok((await page.locator('#evolution-fiche .evolution-alerte').innerText()).includes('très sensibles'));
    await page.evaluate(() => evolutionFiche('Bastia'));
    assert.equal(await page.locator('#evolution-fiche .evolution-alerte').count(), 0);
    // le résumé précise que les classements sont limités aux communes d'au moins 100 habitants
    await page.click('#evolution-bouton-resume');
    assert.ok((await page.locator('#evolution-resume').innerText()).includes('au moins 100 habitants'));
    await page.mouse.click(400, 500);

    // Opp3 : le détail montre le drapeau et l'effectif brut ; la variante robuste change la série
    const fragile = await page.evaluate(() => Object.keys(evolutionDonnees.communes).find((c) => { const o = evolutionDonnees.communes[c]['2021'].composantes.Opp3; return o.actifs_transports > 0 && o.actifs_transports < 5; }));
    await page.evaluate((c) => evolutionFiche(c), fragile);
    await page.click('.evolution-ligne-score[data-variable="Opp3"]');
    const t = (await page.locator('#evolution-fiche').textContent()).replace(/\s+/g, ' ');
    for (const mot of ['effectif estimé', 'au moins une personne', 'très fragile']) assert.ok(t.includes(mot), mot);
    const std = await page.evaluate((c) => ({ seuil: evolutionDonnees.opp3_seuil_transports, opp: evolutionDonnees.communes[c]['2021'].scores_0_10.Opp }), fragile);
    assert.equal(std.seuil, 0);
    await page.check('#evolution-robuste');
    await page.waitForFunction(() => evolutionDonnees.opp3_seuil_transports === 5);
    const rob = await page.evaluate((c) => ({ seuil: evolutionDonnees.opp3_seuil_transports, opp: evolutionDonnees.communes[c]['2021'].scores_0_10.Opp }), fragile);
    assert.equal(rob.seuil, 5);
    assert.notEqual(rob.opp, std.opp, 'le score d\'Opp de la commune change avec la variante');
    assert.ok((await page.locator('#evolution-fiche').textContent()).includes('au moins 5 personnes'), 'fiche mise à jour avec la variante');
    // retour à la série standard
    await page.uncheck('#evolution-robuste');
    await page.waitForFunction(() => evolutionDonnees.opp3_seuil_transports === 0);
    assert.deepEqual(nouvellesErreurs().filter((m) => !/404/.test(m)), []);
  });
});

test('Évolution : fenêtre « Toute la Corse » (tableau des variables, courbes, commune choisie, pondération, fermeture)', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    assert.ok(!(await page.locator('#evolution-global').isVisible()), 'fermée au départ');
    await page.click('#evolution-bouton-global');
    assert.ok(await page.locator('#evolution-global').isVisible(), 'ouverte');
    // 1 ligne d'indice + 3 dimensions + 10 indicateurs
    assert.equal(await page.locator('#evolution-global .evolution-table-global tbody tr').count(), 14);
    const texte = await page.locator('#evolution-global').innerText();
    for (const mot of ['Toute la Corse', 'Opp4', 'Vec4', 'Échelle', 'Dispersion', 'Lien avec l\'indice', 'Courbes']) assert.ok(texte.includes(mot), `« ${mot} » absent`);
    // une courbe (un <path>) par variable ; pas de commune choisie : aucune ligne en pointillé
    assert.equal(await page.locator('#evolution-global svg.evolution-courbes path').count(), 4);
    assert.equal(await page.locator('#evolution-global svg.evolution-courbes path[stroke-dasharray]').count(), 0);
    // la ligne d'Opp4 est la plus forte hausse : la valeur 2021 affichée correspond à la moyenne pondérée calculée par l'appli
    const attendu = await page.evaluate(() => { const v = evolutionVueGlobale(evolutionDonneesCommunes(), true); return v.indicateurs.find((r) => r.cle === 'Opp4').moyenne1.toLocaleString('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 }); });
    const ligneOpp4 = await page.locator('#evolution-global .evolution-table-global tbody tr', { hasText: 'Opp4' }).innerText();
    assert.ok(ligneOpp4.includes(attendu), `Opp4 : « ${ligneOpp4.replace(/\s+/g, ' ')} » ne contient pas ${attendu}`);
    // ouvrir le résumé ferme la fenêtre ; la rouvrir ferme le résumé
    await page.click('#evolution-bouton-resume');
    assert.ok(!(await page.locator('#evolution-global').isVisible()) && await page.locator('#evolution-resume').isVisible());
    await page.click('#evolution-bouton-global');
    assert.ok(await page.locator('#evolution-global').isVisible() && !(await page.locator('#evolution-resume').isVisible()));
    // une commune choisie sur une carte s'ajoute en pointillé, sans fermer la fenêtre
    await page.evaluate(() => evolutionFiche('Ajaccio'));
    assert.ok(await page.locator('#evolution-global').isVisible(), 'reste ouverte');
    assert.equal(await page.locator('#evolution-global svg.evolution-courbes path[stroke-dasharray]').count(), 4);
    assert.ok((await page.locator('#evolution-global').innerText()).includes('Ajaccio'));
    // pondération : décocher change les moyennes
    const avant = await page.locator('#evolution-global .evolution-table-global tbody tr', { hasText: 'Vec1' }).innerText();
    await page.uncheck('#evolution-global-pondere');
    const apres = await page.locator('#evolution-global .evolution-table-global tbody tr', { hasText: 'Vec1' }).innerText();
    assert.notEqual(avant, apres, 'la pondération change les moyennes');
    assert.ok(await page.locator('#evolution-global').isVisible(), 'reste ouverte après le changement de pondération');
    // fermeture : clic extérieur, puis Échap
    await page.mouse.click(400, 500);
    assert.ok(!(await page.locator('#evolution-global').isVisible()), 'clic extérieur');
    await page.click('#evolution-bouton-global');
    await page.keyboard.press('Escape');
    assert.ok(!(await page.locator('#evolution-global').isVisible()), 'Échap');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('Évolution : ⓘ de source à chaque ligne (Opp2 : Mobilités professionnelles pour le jour ; Cho2 : POP1B et NAT1, 16 ans et plus) ; un clic sur ⓘ ne replie pas la ligne', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.click('.tab-button[data-tab="evolutiontab"]');
    await page.waitForFunction(() => typeof evolutionCouches !== 'undefined' && evolutionCouches.variation && document.querySelector('#evolution-legende-annees strong'));
    await page.evaluate(() => evolutionFiche('Bastia'));
    const sources = () => page.$$eval('#evolution-fiche .evolution-src', (e) => e.map((x) => x.dataset.src));
    const s0 = await sources();
    assert.ok(s0.length >= 14, `ⓘ des 4 scores et des 10 indicateurs : ${s0.length}`);
    assert.ok(s0.some((t) => /^Opp2 · Diversité sociale/.test(t) && /Mobilités professionnelles/.test(t)));
    assert.ok(s0.some((t) => /^Cho2 · Influence politique/.test(t) && /POP1B/.test(t) && /16 ans et plus/.test(t)));
    assert.ok(!s0.some((t) => /catégories socioprofessionnelles\)$/m.test(t) && /^Opp2/.test(t) && !/Mobilités/.test(t)));

    await page.click('.evolution-ligne-score[data-variable="Opp2"]');
    const s1 = await sources();
    const jour = s1.filter((t) => /^Présents de jour/.test(t));
    assert.equal(jour.length, 7);
    assert.ok(jour.filter((t) => /Mobilités professionnelles/.test(t)).length === 6 && jour.filter((t) => /Retraités/.test(t) && /commune de résidence/.test(t)).length === 1);
    assert.equal(s1.filter((t) => /^Habitants/.test(t)).length, 8);

    await page.click('.evolution-ligne-score[data-variable="Cho2"]');
    const s2 = await sources();
    assert.ok(s2.some((t) => /^Personnes de 16 ans et plus\n/.test(t) && /POP1B/.test(t)));
    assert.ok(s2.some((t) => /^Étrangers de 18 ans et plus/.test(t) && /NAT1/.test(t)));

    // survol : info-bulle flottante ; clic sur ⓘ : la ligne reste dépliée
    const badge = page.locator('.evolution-ligne-score[data-variable="Cho2"] .evolution-src');
    await badge.hover();
    await page.waitForSelector('#evolution-src-tip:not([hidden])');
    assert.match(await page.locator('#evolution-src-tip').innerText(), /Cho2/);
    await badge.click();
    assert.equal(await page.getAttribute('.evolution-ligne-score[data-variable="Cho2"]', 'aria-expanded'), 'true');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});
