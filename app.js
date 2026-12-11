document.addEventListener('DOMContentLoaded', () => {
  // Menu mobile
  const btn = document.getElementById('menuBtn');
  if (btn) {
    btn.addEventListener('click', () => document.body.classList.toggle('nav-open'));
    document.addEventListener('click', e => {
      if (document.body.classList.contains('nav-open') && !e.target.closest('#sidebar') && !e.target.closest('#menuBtn')) document.body.classList.remove('nav-open');
    });
  }
  // Confirmation avant enregistrement (sauf déconnexion, connexion et formulaires de démonstration)
  document.querySelectorAll('form[method="post"]').forEach(form => {
    if (form.getAttribute('action') === '/logout' || form.classList.contains('login-form')) return;
    form.addEventListener('submit', event => {
      if (form.dataset.confirm === 'false') return;
      const submit = event.submitter;
      if (submit && submit.dataset.noConfirm === 'true') return;
      if (!form.checkValidity()) return;
      if (!window.confirm('Confirmer cette opération ? Vérifiez les informations avant de continuer.')) event.preventDefault();
    });
  });
  // Recherche instantanée dans les tableaux
  document.querySelectorAll('.panel table').forEach(table => {
    const panel = table.closest('.panel');
    if (!panel || panel.querySelector('.table-search') || table.querySelectorAll('tbody tr').length < 4) return;
    const input = document.createElement('input');
    input.type = 'search'; input.className = 'table-search';
    input.placeholder = 'Rechercher dans ce tableau…'; input.setAttribute('aria-label', 'Rechercher dans le tableau');
    const host = table.closest('.scroll') || table;
    host.parentElement.insertBefore(input, host);
    input.addEventListener('input', () => {
      const term = input.value.toLocaleLowerCase('fr');
      table.querySelectorAll('tbody tr').forEach(row => row.hidden = !row.innerText.toLocaleLowerCase('fr').includes(term));
    });
  });
});
