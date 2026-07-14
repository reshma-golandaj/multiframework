const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (character) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character]
));

document.addEventListener('DOMContentLoaded', async () => {
  const options = document.querySelector('#framework-options');
  const form = document.querySelector('#report-form');
  const error = document.querySelector('#report-error');
  const summary = document.querySelector('#report-summary');

  if (summary) {
    const answerSummary = document.querySelector('#answer-summary');
    try {
      const response = await fetch(`/api/reports/${summary.dataset.reportId}/`, { credentials: 'same-origin' });
      const report = await response.json();
      if (!response.ok) throw Error(report.detail || 'Could not load saved answers.');
      answerSummary.innerHTML = `<h2>Saved answers</h2>${report.questions.map((question, index) => `
        <article class="answer-row">
          <p class="eyebrow">Q${index + 1} - ${escapeHtml(question.code)}</p>
          <h3>${escapeHtml(question.text)}</h3>
          <p>${question.answer ? escapeHtml(question.answer) : '<em>No answer provided</em>'}</p>
        </article>`).join('')}`;
    } catch (loadError) {
      answerSummary.innerHTML = `<p class="error">${escapeHtml(loadError.message)}</p>`;
    }
    return;
  }

  if (!form) return;

  try {
    const response = await fetch('/api/frameworks/', { credentials: 'same-origin' });
    const frameworks = await response.json();
    if (!response.ok) throw Error(frameworks.detail || 'Could not load frameworks.');
    options.innerHTML = frameworks.map((framework) => `
      <label class="framework-option">
        <input type="checkbox" value="${Number(framework.id)}">
        <span class="badge" style="background:${framework.color}">${framework.code}</span>${framework.name}
      </label>`).join('');
  } catch (loadError) {
    options.textContent = loadError.message;
    error.textContent = 'Framework selection is unavailable.';
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const frameworkIds = [...options.querySelectorAll('input:checked')].map((input) => Number(input.value));
    if (!frameworkIds.length) { error.textContent = 'Select at least one framework.'; return; }
    try {
      const response = await fetch('/api/reports/', {
        method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reporting_year: document.querySelector('#reporting-year').value, framework_ids: frameworkIds }),
      });
      const report = await response.json();
      if (!response.ok) throw Error(report.detail || 'Could not create report.');
      window.location.assign(`/reports/${report.id}/questionnaire/`);
    } catch (submitError) { error.textContent = submitError.message; }
  });
});
