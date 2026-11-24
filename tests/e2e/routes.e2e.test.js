'use strict';
/** Routes à la demande : à l'ouverture, seul le fichier allégé des nationales est demandé ; chaque autre fichier l'est quand sa case est cochée, une seule fois. */
const test = require('node:test');
const assert = require('node:assert/strict');
const { demarrerServeur, disponibilite, ouvrirAppli } = require('./helpers/navigateur');

const dispo = disponibilite();
const sauter = dispo.ok ? false : dispo.raison;
const nbSegments = (page) => page.$$eval('#map-oppchovec .leaflet-routes-pane path', (e) => e.length);

async function avecContexte(fonction) {
  const serveur = await demarrerServeur();
  const navigateur = await dispo.playwright.chromium.launch({ executablePath: dispo.exe });
  try {
    const contexte = await navigateur.newContext();
    await fonction(contexte, serveur.url);
    await contexte.close();
  } finally {
    await navigateur.close();
    await serveur.fermer();
  }
}

test('routes à la demande : nationales allégées à l\'ouverture, autres fichiers au premier affichage, aucun doublon après un redessin', { skip: sauter }, async () => {
  await avecContexte(async (contexte, url) => {
    const demandes = [];
    contexte.on('request', (r) => { if (/routes[^/]*\.geojson/.test(r.url())) demandes.push(r.url().split('/').pop().split('?')[0]); });
    const { page, nouvellesErreurs } = await ouvrirAppli(contexte, url);
    await page.waitForFunction(() => document.querySelectorAll('#map-oppchovec .leaflet-routes-pane path').length === 647, null, { timeout: 30000 });
    assert.deepEqual(demandes, ['routes_nationales_legeres.geojson']);

    await page.check('#checkbox-departementales');
    await page.waitForFunction(() => routesGeojson.departementales && routesLayers.oppchovec.departementales && cartes.oppchovec.hasLayer(routesLayers.oppchovec.departementales), null, { timeout: 30000 });
    assert.deepEqual(demandes, ['routes_nationales_legeres.geojson', 'routes_departementales.geojson']);
    assert.ok(await nbSegments(page) > 647);
    await page.uncheck('#checkbox-departementales');
    assert.equal(await nbSegments(page), 647);
    await page.check('#checkbox-departementales');
    await page.uncheck('#checkbox-departementales');
    assert.equal(demandes.length, 2, 'le fichier n\'est pas redemandé');

    // redessiner une carte (passage à l'échelle EPCI puis retour) ne doit pas empiler de couches
    await page.check('#echelle-epci-case');
    await page.waitForFunction(() => geojsonLayers.oppchovec.getLayers().length === 19, null, { timeout: 30000 });
    await page.uncheck('#echelle-epci-case');
    await page.waitForFunction(() => geojsonLayers.oppchovec.getLayers().length === 360, null, { timeout: 30000 });
    assert.equal(await nbSegments(page), 647);
    await page.uncheck('#checkbox-nationales');
    assert.equal(await nbSegments(page), 0);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('routes à la demande : si un fichier ne se charge pas, la case se décoche et le dit, sans bloquer l\'appli', { skip: sauter }, async () => {
  await avecContexte(async (contexte, url) => {
    await contexte.route(/routes_communales\.geojson/, (r) => r.fulfill({ status: 404, body: '' }));
    const { page } = await ouvrirAppli(contexte, url);
    await page.click('#checkbox-communales');   // pas page.check : le 404 simulé décoche la case avant que Playwright vérifie qu'elle est cochée
    await page.waitForFunction(() => !document.getElementById('checkbox-communales').checked, null, { timeout: 15000 });
    assert.match(await page.locator('#checkbox-communales').locator('..').innerText(), /non chargé/);
    assert.equal(await page.evaluate(() => Object.keys(indiceFinale).length), 360);
    assert.equal(await nbSegments(page), 647);
  });
});

test('routes : la source du réseau (IGN, BD Corse, data.corsica, 2008, fond de carte) figure dans l\'infobulle du titre et des légendes, dans les deux langues', { skip: sauter }, async () => {
  await avecContexte(async (contexte, url) => {
    const { page, nouvellesErreurs } = await ouvrirAppli(contexte, url);
    await page.waitForFunction(() => document.querySelectorAll('.legende-routes').length >= 4, null, { timeout: 30000 });
    const attendu = 'Réseau routier : IGN, BD Corse, diffusé par data.corsica, mise à jour du 13 février 2008 ; fond de carte uniquement.';
    assert.equal(await page.getAttribute('#info-source-routes', 'title'), attendu);
    assert.match(await page.locator('[data-translate="routes-title"]').innerText(), /Affichage des routes/);
    const titres = await page.$$eval('.legende-routes', (e) => e.map((x) => x.title));
    assert.ok(titres.length >= 4);
    for (const t of titres) assert.equal(t, attendu);
    await page.check('#checkbox-english');
    assert.match(await page.getAttribute('#info-source-routes', 'title'), /^Road network: IGN, BD Corse/);
    assert.equal(await page.locator('#info-source-routes').count(), 1);
    await page.uncheck('#checkbox-english');
    assert.deepEqual(nouvellesErreurs(), []);
  });
});
