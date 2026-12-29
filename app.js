const predictBtn = document.getElementById('predictBtn');
predictBtn.addEventListener('click', async () => {
  const ageGroup = document.getElementById('ageGroup').value;
  const symptoms = [...document.querySelectorAll('.symptom input:checked')].map(input => input.value);
  if (!ageGroup) {
    alert('Please choose an age group first.');
    return;
  }
  predictBtn.disabled = true;
  predictBtn.innerHTML = 'Updating model…';
  try {
    const response = await fetch('/api/predict', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({age_group: ageGroup, symptoms})
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error(result.message || 'Could not calculate the example result.');
    renderResult(result);
    await loadHistory();
  } catch (error) {
    alert(error.message || 'Something went wrong.');
  } finally {
    predictBtn.disabled = false;
    predictBtn.innerHTML = 'Explore probability <span>→</span>';
  }
});

function renderResult(result) {
  document.getElementById('emptyResult').hidden = true;
  const content = document.getElementById('resultContent');
  content.hidden = false;
  document.getElementById('topLabel').textContent = result.top_label;
  document.getElementById('topProbability').textContent = `${result.top_probability}%`;
  document.getElementById('bars').innerHTML = result.results.map(item => `
    <div class="bar-row">
      <div class="bar-label"><span>${escapeHtml(item.label)}</span><b>${item.probability.toFixed(1)}%</b></div>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.max(0, Math.min(100, item.probability))}%"></div></div>
    </div>`).join('');
}
async function loadHistory() {
  const response = await fetch('/api/history');
  const rows = await response.json();
  const body = document.getElementById('historyBody');
  if (!rows.length) {
    body.innerHTML = '<tr><td colspan="5" class="empty-cell">No checks yet.</td></tr>';
    return;
  }
  body.innerHTML = rows.map(row => `<tr>
    <td>${escapeHtml(row.age_group)}</td>
    <td>${escapeHtml(row.symptoms)}</td>
    <td class="top-pattern">${escapeHtml(row.top_pattern)}</td>
    <td><span class="prob-pill">${Number(row.probability).toFixed(1)}%</span></td>
    <td>${escapeHtml(row.checked_at)}</td>
  </tr>`).join('');
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
document.getElementById('clearBtn').addEventListener('click', async () => {
  if (!confirm('Clear all saved demo checks?')) return;
  const response = await fetch('/api/clear', {method:'POST'});
  const result = await response.json();
  if (result.ok) await loadHistory();
});
loadHistory();
