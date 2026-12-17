let token = '';
let currentFounder = '';
const $ = id => document.getElementById(id);
function esc(value) { return String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function setStatus(message, isError=false) { $('connection-status').textContent = message; $('connection-status').classList.toggle('error', isError); }
async function api(path, options={}) {
  if (!token) throw new Error('Connect with a founder token first.');
  const response = await fetch(path, { ...options, headers: { 'Content-Type':'application/json', 'Authorization':`Bearer ${token}`, ...(options.headers || {}) }});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
function pretty(value) { return JSON.stringify(value, null, 2); }
async function refreshAll() {
  const [context, tasks, memory, decisions, events] = await Promise.all([
    api('/api/hub/context'), api('/api/hub/tasks'), api('/api/hub/memory'), api('/api/hub/decisions'), api('/api/hub/events?limit=20')
  ]);
  currentFounder = context.actor;
  $('context-view').innerHTML = `
    <div class="hub-item"><strong>${esc(context.context.company.name)}</strong><small>Snapshot: ${esc(context.context.context_provenance.id)} · ${esc(context.context.context_provenance.created_at)} · ${esc(context.context.context_provenance.source)}</small><p>${esc(context.context.company.purpose)}</p></div>
    <div class="hub-item"><strong>Customer hypothesis</strong><p>${esc(context.context.customer.primary_hypothesis)}</p><small class="hub-muted">${esc(context.context.customer.validation_status)}</small></div>
    <div class="hub-item"><strong>Product scope</strong><p>${esc(context.context.product.one_line_value_proposition)}</p><small>${esc(context.context.product.mvp_features.join(' · '))}</small></div>
    <div class="hub-item"><strong>Governance and safety policies</strong><p>${esc(context.context.policies.agent_governance)}</p><small>${esc(context.context.policies.dietary_safety)}</small></div>
    <div class="hub-item"><strong>Context approval: ${esc(context.context.context_provenance.status)}</strong><small>Approved by: ${esc((context.context.context_provenance.approvers || []).join(', ') || 'No founders yet')}</small>${context.context.context_provenance.status !== 'approved' ? '<div class="hub-item-actions"><button class="hub-button" id="approve-context-button">Confirm this context</button></div><small>Two distinct founders must confirm before the Knowledge Agent treats the base context as approved.</small>' : '<small>Approved at ' + esc(context.context.context_provenance.approved_at || '') + '</small>'}</div>`;
  const approveContextButton = $('approve-context-button');
  if (approveContextButton) approveContextButton.addEventListener('click', async () => {
    try { const result = await api('/api/hub/context/approve', {method:'POST'}); setStatus(result.message); await refreshAll(); }
    catch (error) { setStatus(error.message, true); }
  });
  const openTasks = tasks.items.filter(t => t.status !== 'done').length;
  const pendingMem = memory.items.filter(m => m.status === 'proposed').length;
  $('kpi-tasks').textContent = openTasks;
  $('kpi-memory').textContent = pendingMem;
  $('kpi-events').textContent = events.items.length;
  renderTasks(tasks.items);
  renderMemory(memory.items);
  renderDecisions(decisions.items);
  renderEvents(events.items);
}
function renderTasks(items) {
  $('task-list').innerHTML = items.length ? items.map(task => `
    <div class="hub-item"><strong>${esc(task.title)}</strong><small>${esc(task.id)} · ${esc(task.area)} · Assigned: ${esc(task.assigned_to || 'Unassigned')} · By: ${esc(task.created_by)}</small><p>${esc(task.description)}</p>
    <div class="hub-item-actions"><select data-task-status="${esc(task.id)}"><option value="todo" ${task.status==='todo'?'selected':''}>To do</option><option value="doing" ${task.status==='doing'?'selected':''}>Doing</option><option value="blocked" ${task.status==='blocked'?'selected':''}>Blocked</option><option value="done" ${task.status==='done'?'selected':''}>Done</option></select><button class="hub-button secondary" data-update-task="${esc(task.id)}">Update</button></div></div>`).join('') : '<p class="hub-muted">No tasks yet. Add one or ask the Operations Agent to create follow-ups.</p>';
  document.querySelectorAll('[data-update-task]').forEach(button => button.addEventListener('click', async () => {
    const id = button.dataset.updateTask;
    const status = document.querySelector(`[data-task-status="${CSS.escape(id)}"]`).value;
    try { await api(`/api/hub/tasks/${encodeURIComponent(id)}`, {method:'PATCH', body:JSON.stringify({status})}); await refreshAll(); }
    catch (error) { alert(error.message); }
  }));
}
function renderMemory(items) {
  $('memory-list').innerHTML = items.length ? items.map(item => `
    <div class="hub-item"><strong>${esc(item.category)} <span class="hub-code">${esc(item.status)}</span></strong><small>${esc(item.id)} · Proposed by ${esc(item.created_by)} · ${esc(item.created_at)}</small><p>${esc(item.content)}</p><small>Source: ${esc(item.source)}</small>
    ${item.status === 'proposed' ? `<div class="hub-item-actions"><button class="hub-button" data-approve-memory="${esc(item.id)}">Approve</button><button class="hub-button secondary" data-reject-memory="${esc(item.id)}">Reject</button></div>` : `<small>Reviewed by ${esc(item.approved_by || '—')} ${esc(item.approved_at || '')}</small>`}</div>`).join('') : '<p class="hub-muted">No memory entries yet.</p>';
  document.querySelectorAll('[data-approve-memory]').forEach(button => button.addEventListener('click', async () => {
    try { await api(`/api/hub/memory/${encodeURIComponent(button.dataset.approveMemory)}/approve`, {method:'POST'}); await refreshAll(); }
    catch (error) { alert(error.message); }
  }));
  document.querySelectorAll('[data-reject-memory]').forEach(button => button.addEventListener('click', async () => {
    try { await api(`/api/hub/memory/${encodeURIComponent(button.dataset.rejectMemory)}/reject`, {method:'POST'}); await refreshAll(); }
    catch (error) { alert(error.message); }
  }));
}
function renderDecisions(items) {
  $('decision-list').innerHTML = items.length ? items.map(item => `
    <div class="hub-item"><strong>${esc(item.title)} <span class="hub-code">${esc(item.status)}</span></strong><small>${esc(item.id)} · Proposed by ${esc(item.proposed_by)} · Votes ${esc((item.approvals || []).length)}/${esc(item.required_approvals)}</small>
    <p><b>Options:</b> ${esc((item.options || []).join(' · '))}</p><p><b>Recommendation:</b> ${esc(item.recommendation)}</p><small>${esc(item.rationale)}</small>
    ${item.status === 'proposed' ? `<div class="hub-item-actions"><button class="hub-button" data-vote-decision="${esc(item.id)}">Vote to approve</button></div>` : `<small>Approved by ${esc(item.approved_by || (item.approvals || []).join(', '))}</small>`}</div>`).join('') : '<p class="hub-muted">No decision proposals yet.</p>';
  document.querySelectorAll('[data-vote-decision]').forEach(button => button.addEventListener('click', async () => {
    try { const result = await api(`/api/hub/decisions/${encodeURIComponent(button.dataset.voteDecision)}/approve`, {method:'POST'}); alert(result.message || `Decision status: ${result.status}`); await refreshAll(); }
    catch (error) { alert(error.message); }
  }));
}
function renderEvents(items) {
  $('event-list').innerHTML = items.length ? items.map(item => `<div class="hub-item"><strong>${esc(item.summary)}</strong><small>${esc(item.created_at)} · ${esc(item.actor)} · ${esc(item.event_type)} · ${esc(item.entity_id)}</small></div>`).join('') : '<p class="hub-muted">No activity recorded.</p>';
}
$('connect-button').addEventListener('click', async () => {
  token = $('hub-token').value.trim();
  if (!token) return setStatus('Enter a founder token.', true);
  try { const data = await api('/api/hub/context'); currentFounder = data.actor; setStatus(`Connected as ${currentFounder}.`); await refreshAll(); }
  catch (error) { token = ''; setStatus(error.message, true); }
});
$('task-form').addEventListener('submit', async event => {
  event.preventDefault();
  try {
    await api('/api/hub/tasks', {method:'POST', body:JSON.stringify({title:$('task-title').value, description:$('task-description').value, area:$('task-area').value, assigned_to:$('task-assignee').value || null})});
    $('task-form').reset(); await refreshAll();
  } catch (error) { alert(error.message); }
});
$('decision-form').addEventListener('submit', async event => {
  event.preventDefault();
  try {
    const options = $('decision-options').value.split(',').map(value => value.trim()).filter(Boolean);
    if (options.length < 2) throw new Error('Enter at least two options separated by commas.');
    const requiresUnanimity = $('decision-unanimous').checked;
    const result = await api('/api/hub/decisions/proposals', {method:'POST', body:JSON.stringify({title:$('decision-title').value, options, recommendation:$('decision-recommendation').value, rationale:$('decision-rationale').value, requires_unanimity:requiresUnanimity})});
    $('decision-form').reset(); alert(`Submitted ${result.id}. ${requiresUnanimity ? 'All three founders' : 'Two founders'} must approve.`); await refreshAll();
  } catch (error) { alert(error.message); }
});
$('memory-form').addEventListener('submit', async event => {
  event.preventDefault();
  try {
    const result = await api('/api/hub/memory/proposals', {method:'POST', body:JSON.stringify({category:$('memory-category').value, content:$('memory-content').value, source:$('memory-source').value})});
    $('memory-form').reset(); alert(`Submitted ${result.id}. A different founder must approve it.`); await refreshAll();
  } catch (error) { alert(error.message); }
});
$('run-knowledge').addEventListener('click', async () => {
  try { const result = await api('/api/hub/agents/knowledge_agent/run', {method:'POST', body:JSON.stringify({question:$('knowledge-question').value || 'Summarize the product and customer hypothesis'})}); $('knowledge-output').textContent = pretty(result.result); await refreshAll(); }
  catch (error) { $('knowledge-output').textContent = error.message; }
});
$('run-operations').addEventListener('click', async () => {
  try { const result = await api('/api/hub/agents/operations_agent/run', {method:'POST', body:JSON.stringify({task_type:'standup_summary', payload:{}})}); $('operations-output').textContent = pretty(result.result); await refreshAll(); }
  catch (error) { $('operations-output').textContent = error.message; }
});
