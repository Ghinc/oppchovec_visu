// Version de l'outil décrite dans la thèse : seuls OppChoVec, Opp, Cho, Vec, Comparer ma commune, ELECTRE TRI et Évolution sont proposés.
// Les boutons des autres onglets sont masqués, leur code et leur contenu restent ; pour les réafficher : window.SITE_TOUS_ONGLETS = true.
(function () {
  if (window.SITE_TOUS_ONGLETS) return;
  var proposes = ['oppchovectab', 'opptab', 'chotab', 'vectab', 'comparertab', 'electretab', 'evolutiontab'];
  document.querySelectorAll('.tab-button[data-tab]').forEach(function (b) {
    if (proposes.indexOf(b.getAttribute('data-tab')) < 0) b.style.setProperty('display', 'none', 'important');
  });
})();
