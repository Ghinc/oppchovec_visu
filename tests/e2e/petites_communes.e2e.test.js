'use strict';
// Signalement des petites communes : désactivé par défaut ; hachures et ligne de légende sur les quatre cartes quand la case est cochée ; rien à l'échelle EPCI.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { test, avecAppli, sauter, WEB } = require('./helpers/contexte');

const epci = JSON.parse(fs.readFileSync(path.join(WEB, 'epci_agregation.json'), 'utf8')).epci;
const attendues = epci.flatMap((e) => Object.entries(e.communes)).filter(([, c]) => c.pop_annee['2023'] < 100).map(([n]) => n).sort();
const CARTES = ['oppchovec', 'opp', 'cho', 'vec'];
const hachures = (page, t) => page.$$eval(`#map-${t} .leaflet-petitesCommunes-pane path`, (e) => e.length);
const lignes = (page, t) => page.$$eval(`#map-${t} .legende-petites-communes`, (e) => e.length);

test('petites communes : désactivé par défaut, aucune requête ni hachure ; la case hachure 121 communes sur les quatre cartes, avec une ligne de légende', { skip: sauter }, async () => {
  assert.equal(attendues.length, 121);
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    assert.equal(await page.isChecked('#checkbox-petites-communes'), false);
    for (const t of CARTES) {
      assert.equal(await hachures(page, t), 0);
      assert.equal(await lignes(page, t), 0);
    }
    await page.check('#checkbox-petites-communes');
    await page.waitForFunction(() => document.querySelectorAll('#map-vec .legende-petites-communes').length === 1);
    for (const t of CARTES) {
      assert.equal(await hachures(page, t), attendues.length);
      assert.equal(await lignes(page, t), 1);
    }
    const noms = await page.evaluate(() => petitesCommunesCouches.oppchovec.getLayers().map((l) => l.feature.properties.nom).sort());
    assert.deepEqual(noms, attendues);

    // la couleur de la commune reste celle de sa classe, et les clics lui parviennent
    const fond = await page.evaluate((n) => [geojsonLayers.oppchovec.getLayers().find((l) => l.feature.properties.nom === n).options.fillColor, document.querySelector('#map-oppchovec .leaflet-petitesCommunes-pane').style.pointerEvents], attendues[0]);
    assert.match(fond[0], /^#/);
    assert.equal(fond[1], 'none');
    assert.match(await page.locator('#map-oppchovec .legende-petites-communes').innerText(), /moins de 100 habitants/);

    await page.check('#checkbox-english');
    assert.match(await page.locator('#map-oppchovec .legende-petites-communes').innerText(), /under 100 inhabitants/);
    await page.uncheck('#checkbox-english');

    await page.uncheck('#checkbox-petites-communes');
    await page.waitForFunction(() => document.querySelectorAll('#map-vec .legende-petites-communes').length === 0);
    for (const t of CARTES) assert.equal(await hachures(page, t), 0);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('petites communes : à l\'échelle EPCI rien n\'est signalé, au retour aux communes le marquage revient une seule fois', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    await page.check('#checkbox-petites-communes');
    await page.waitForFunction(() => document.querySelectorAll('#map-oppchovec .legende-petites-communes').length === 1);
    await page.check('#echelle-epci-case');
    await page.waitForFunction(() => geojsonLayers.oppchovec.getLayers().length === 19);
    await page.waitForFunction(() => document.querySelectorAll('#map-oppchovec .leaflet-petitesCommunes-pane path').length === 0);
    assert.equal(await lignes(page, 'oppchovec'), 0);
    await page.uncheck('#echelle-epci-case');
    await page.waitForFunction(() => geojsonLayers.oppchovec.getLayers().length === 360);
    await page.waitForFunction(() => document.querySelectorAll('#map-oppchovec .legende-petites-communes').length === 1);
    assert.equal(await hachures(page, 'oppchovec'), attendues.length);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});

test('petites communes : mention « valeurs à lire avec prudence » toujours visible dans la fiche (case décochée), absente pour une grande commune, traduite', { skip: sauter }, async () => {
  await avecAppli(async ({ page, nouvellesErreurs }) => {
    assert.equal(await page.isChecked('#checkbox-petites-communes'), false);
    const mention = '#resultCommune .mention-petite-commune';
    await page.evaluate((n) => afficherCommune(n), attendues[0]);
    await page.waitForSelector(`${mention}:not([hidden])`);
    assert.equal((await page.locator(mention).innerText()).trim(), '⚠ Petite commune : valeurs à lire avec prudence');
    assert.match(await page.locator(mention).getAttribute('title'), /Population municipale 2023 \(INSEE\) : \d+ habitants/);
    await page.check('#checkbox-english');
    assert.match(await page.locator(mention).innerText(), /Small municipality/);
    await page.uncheck('#checkbox-english');

    await page.evaluate(() => afficherCommune('Ajaccio'));
    await page.waitForFunction(() => /Ajaccio/.test(document.getElementById('resultCommune').textContent));
    await page.waitForTimeout(200);
    assert.equal(await page.locator(`${mention}:not([hidden])`).count(), 0);

    // toutes les petites communes ont la mention, aucune autre
    const r = await page.evaluate(() => Object.keys(indicateursCommune).filter((n) => petiteCommunePopulation(n) < 100).sort());
    assert.deepEqual(r, attendues);
    assert.deepEqual(nouvellesErreurs(), []);
  });
});
