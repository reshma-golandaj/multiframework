const api = (url, options = {}) => fetch(`/${url}`, {
  credentials: 'same-origin',
  headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  ...options,
}).then(async (response) => {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw Error(data.detail || 'Request failed');
  return data;
});

const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (character) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character]
));

document.addEventListener('DOMContentLoaded', () => {
  const logoutButton = document.querySelector('#logout-button');
  if (logoutButton) logoutButton.addEventListener('click', async () => {
    try {
      await api('api/auth/logout/', { method: 'POST' });
      window.location.assign('/');
    } catch (_) {
      window.alert('Unable to sign out. Please try again.');
    }
  });

  const list = document.querySelector('#report-list');
  if (!list) return;
  api('api/reports/').then((reports) => {
    list.innerHTML = reports.length ? reports.map((report) => `
      <article class="report-row">
        <div><h2>${escapeHtml(report.reporting_year)}</h2>
          ${report.frameworks.map((framework) => `<span class="badge">${escapeHtml(framework)}</span>`).join('')}
        </div>
        <a class="button" href="/reports/${Number(report.id)}/questionnaire/">Open</a>
      </article>`).join('') : '<div class="summary-card">No reports yet. <a href="/reports/create/">Create one</a> to start.</div>';
  }).catch((error) => { list.innerHTML = `<p class="error">${escapeHtml(error.message)}</p>`; });
});
