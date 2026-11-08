// Signalement des petites communes sur les cartes OppChoVec, Opp, Cho et Vec : hachures par-dessus la couleur de la commune, ligne dans la légende.
// Désactivé par défaut (case de la barre latérale). Même seuil que l'onglet Évolution : moins de 100 habitants. Population municipale 2023 (epci_agregation.json).
// Chargé avant script.js ; utilise cartes et geojsonLayers (script.js), epciDonnees et epciChargerDonnees (epci.js).
const PETITES_COMMUNES_SEUIL = 100;
const PETITES_COMMUNES_CARTES = ['oppchovec', 'opp', 'cho', 'vec'];
const PETITES_COMMUNES_PANE = 'petitesCommunesPane';
const petitesCommunesCouches = {};

function petitesCommunesTexte() {
    return langueFrancais ? `Commune de moins de ${PETITES_COMMUNES_SEUIL} habitants` : `Municipality under ${PETITES_COMMUNES_SEUIL} inhabitants`;
}

// Noms des communes sous le seuil (population municipale 2023)
function petitesCommunesNoms() {
    const noms = new Set();
    for (const e of epciDonnees.epci) {
        for (const [nom, c] of Object.entries(e.communes)) {
            if (c.pop_annee['2023'] < PETITES_COMMUNES_SEUIL) noms.add(nom);
        }
    }
    return noms;
}

function petitesCommunesRetirer(type) {
    const carte = cartes[type];
    if (carte && petitesCommunesCouches[type]) carte.removeLayer(petitesCommunesCouches[type]);
    delete petitesCommunesCouches[type];
    if (carte) {
        const ligne = carte.getContainer().querySelector('.legende-petites-communes');
        if (ligne) ligne.remove();
    }
}

function petitesCommunesLigneLegende(type) {
    const legende = cartes[type].getContainer().querySelector('.info.legend');
    if (!legende) return;
    const ligne = document.createElement('div');
    ligne.className = 'legende-petites-communes';
    ligne.style.cssText = 'display: flex; align-items: center; margin: 5px 0;';
    ligne.innerHTML = `<svg width="30" height="14" style="margin-right: 8px; border: 1px solid #333;">
            <defs><pattern id="motif-legende-petites-${type}" patternUnits="userSpaceOnUse" width="6" height="6" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#222" stroke-width="1.3" /></pattern></defs>
            <rect width="30" height="14" fill="url(#motif-legende-petites-${type})" />
        </svg><span class="legende-petites-communes-texte" style="font-size: 11px;">${petitesCommunesTexte()}</span>`;
    legende.appendChild(ligne);
}

function petitesCommunesDessiner(type, noms) {
    const carte = cartes[type];
    const couche = geojsonLayers[type];
    if (!carte || !couche) return;
    petitesCommunesRetirer(type);

    if (!carte.getPane(PETITES_COMMUNES_PANE)) {
        const pane = carte.createPane(PETITES_COMMUNES_PANE);
        pane.style.zIndex = 420;                 // au-dessus des communes (400), sous les routes (450)
        pane.style.pointerEvents = 'none';       // les clics passent à la commune
    }
    if (!carte.petitesCommunesRendu) carte.petitesCommunesRendu = L.svg({ pane: PETITES_COMMUNES_PANE });

    const features = couche.getLayers().map(l => l.feature).filter(f => f && noms.has(f.properties.nom));
    const hachures = L.geoJSON({ type: 'FeatureCollection', features }, {
        pane: PETITES_COMMUNES_PANE,
        renderer: carte.petitesCommunesRendu,
        interactive: false,
        style: { stroke: false, fill: true, fillOpacity: 1 }
    }).addTo(carte);
    petitesCommunesCouches[type] = hachures;

    // Le motif est posé dans le SVG de ce pane : la couleur de la commune reste visible entre les traits
    const svg = carte.getPane(PETITES_COMMUNES_PANE).querySelector('svg');
    const id = `motif-petites-communes-${type}`;
    if (svg && !svg.querySelector(`#${id}`)) {
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        defs.innerHTML = `<pattern id="${id}" patternUnits="userSpaceOnUse" width="6" height="6" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#222" stroke-width="1.3" /></pattern>`;
        svg.insertBefore(defs, svg.firstChild);
    }
    hachures.eachLayer(l => l.getElement().setAttribute('fill', `url(#${id})`));

    petitesCommunesLigneLegende(type);
}

// Met à jour une carte (ou les quatre) selon la case et l'échelle : à l'échelle EPCI, les communes ne sont pas dessinées, donc rien n'est signalé
async function mettreAJourPetitesCommunes(type) {
    const cases = () => document.getElementById('checkbox-petites-communes');
    const actif = () => !!cases() && cases().checked && !(typeof echelleEstEPCI === 'function' && echelleEstEPCI());
    const types = type ? [type] : PETITES_COMMUNES_CARTES;
    if (!actif()) {
        types.forEach(t => { if (PETITES_COMMUNES_CARTES.includes(t)) petitesCommunesRetirer(t); });
        return;
    }
    if (!await epciChargerDonnees()) {
        cases().checked = false;
        console.warn('Petites communes : populations non chargées');
        return;
    }
    if (!actif()) return;                        // la case a pu changer pendant le chargement
    const noms = petitesCommunesNoms();
    types.forEach(t => { if (PETITES_COMMUNES_CARTES.includes(t)) petitesCommunesDessiner(t, noms); });
}

// Mention toujours visible dans la fiche d'une commune de moins de 100 habitants (indépendante de la case des hachures).
// La population est lue dans epci_agregation.json : si le fichier n'est pas encore chargé, la mention apparaît dès qu'il l'est.
function petiteCommuneMentionTexte() {
    return langueFrancais ? 'Petite commune : valeurs à lire avec prudence' : 'Small municipality: read the values with caution';
}

function petiteCommunePopulation(nom) {
    if (typeof epciDonnees === 'undefined' || !epciDonnees) return undefined;
    for (const e of epciDonnees.epci) if (e.communes[nom]) return e.communes[nom].pop_annee['2023'];
    return undefined;
}

function petiteCommuneMentionRemplir(el, nom) {
    const pop = petiteCommunePopulation(nom);
    if (pop === undefined || !(pop < PETITES_COMMUNES_SEUIL)) { el.hidden = true; return; }
    el.querySelector('.mention-petite-commune-texte').textContent = petiteCommuneMentionTexte();
    el.title = langueFrancais
        ? `Population municipale 2023 (INSEE) : ${pop} habitants. Sous ${PETITES_COMMUNES_SEUIL} habitants, les indicateurs reposent sur de très petits effectifs.`
        : `Municipal population 2023 (INSEE): ${pop} inhabitants. Below ${PETITES_COMMUNES_SEUIL} inhabitants, indicators rest on very small counts.`;
    el.hidden = false;
}

// À insérer dans la fiche ; appeler ensuite petiteCommuneMentionCompleter(nom)
function htmlMentionPetiteCommune(nom) {
    return `<p class="mention-petite-commune" data-commune="${nom.replace(/"/g, '&quot;')}" hidden style="margin: 4px 0 8px; padding: 4px 8px; border-left: 3px solid #b07a00; background: #fff6e0; color: #5a3d00; font-size: 0.9em;">⚠ <span class="mention-petite-commune-texte">${petiteCommuneMentionTexte()}</span></p>`;
}

async function petiteCommuneMentionCompleter(nom) {
    const trouver = () => [...document.querySelectorAll('.mention-petite-commune')].filter(el => el.dataset.commune === nom);
    if (!(typeof epciDonnees !== 'undefined' && epciDonnees)) {
        if (typeof epciChargerDonnees !== 'function' || !await epciChargerDonnees()) return;
    }
    trouver().forEach(el => petiteCommuneMentionRemplir(el, nom));
}

// Changement de langue
function petiteCommuneMentionTraduire() {
    document.querySelectorAll('.mention-petite-commune').forEach(el => { if (!el.hidden) petiteCommuneMentionRemplir(el, el.dataset.commune); });
}
