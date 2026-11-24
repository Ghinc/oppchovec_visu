// Version de l'outil décrite dans la thèse : seuls OppChoVec, Opp, Cho, Vec, Comparer ma commune, ELECTRE TRI et Évolution sont proposés.
// Les boutons des autres onglets (et trois sections du panneau de gauche) sont masqués, leur code et leur contenu restent ; pour les réafficher : window.SITE_TOUS_ONGLETS = true.
(function () {
  if (window.SITE_TOUS_ONGLETS) return;
  var proposes = ['oppchovectab', 'opptab', 'chotab', 'vectab', 'comparertab', 'electretab', 'evolutiontab'];
  document.querySelectorAll('.tab-button[data-tab]').forEach(function (b) {
    if (proposes.indexOf(b.getAttribute('data-tab')) < 0) b.style.setProperty('display', 'none', 'important');
  });
  // Panneau de gauche : sections Routes, Langue et Pondérations masquées (réglages par défaut gardés : routes nationales,
  // français, copyright affiché, poids de Betti) ; Téléchargements devient la section 2
  ['checkbox-nationales', 'checkbox-english', 'btn-toggle-pk'].forEach(function (id) {
    var el = document.getElementById(id), section = el && el.closest('.section');
    if (section) { section.style.display = 'none'; section.classList.add('section-masquee-these'); }
  });
  var titre = document.getElementById('titre-telechargements');
  if (titre) titre.textContent = '2. Téléchargements';
})();
