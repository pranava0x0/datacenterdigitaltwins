/* Read-only evidence disclosures: fetch only when the containing details opens. */
(function () {
  'use strict';
  const requests = new Map();
  function element(tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function label(value) { return String(value).replace(/-/g, ' '); }
  function line(parent, text) { parent.appendChild(element('p', text)); }
  function sourceLink(parent, source, locator) {
    if (!source) return;
    const url = new URL(source.url, window.location.href);
    if (url.protocol !== 'https:') return;
    const link = element('a', source.title);
    link.href = url.href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    parent.appendChild(link);
    parent.appendChild(document.createTextNode(' — ' + locator + ' (' + (source.primary ? 'primary source' : 'secondary / prior report') + ')'));
  }
  function show(container, report, tid) {
    const twin = report.twins && report.twins[tid];
    if (!twin) {
      line(container, 'No evidence inventory is available for this twin. Physical validation is unknown.');
      return;
    }
    const sources = new Map((report.sources || []).map(s => [s.id, s]));
    const coverage = twin.coverage;
    const count = coverage.total_parameters;
    line(container, count === null
      ? 'Parameter evidence: inventory not migrated; total parameter coverage is unknown.'
      : 'Parameter evidence: ' + coverage.documented_parameters + ' of ' + count + ' parameters documented in the declared pilot inventory.');
    line(container, twin.inventory_scope);
    line(container, 'This coverage describes the declared inventory only. It does not establish whole-model completeness or physical accuracy.');
    line(container, 'Physical validation: ' + label(twin.validation.status) + '. ' + twin.validation.reason + '.');
    const claimList = element('ul');
    for (const claim of twin.claims || []) {
      const item = element('li');
      const value = claim.value === null ? 'unknown' : JSON.stringify(claim.value) + ' ' + claim.unit;
      item.appendChild(element('strong', claim.parameter + ': ' + value + ' (' + label(claim.confidence) + ')'));
      if (claim.model_value !== undefined) line(item, 'Current model assumption: ' + JSON.stringify(claim.model_value) + ' ' + claim.unit + '.');
      line(item, 'Scope: ' + claim.scope + '. Phase: ' + claim.phase + '. Status: ' + claim.status + '.');
      line(item, claim.rationale);
      line(item, 'Uncertainty: ' + claim.uncertainty);
      for (const ref of claim.sources || []) {
        const p = element('p'); sourceLink(p, sources.get(ref.source_id), ref.locator); item.appendChild(p);
      }
      claimList.appendChild(item);
    }
    if (claimList.children.length) {
      container.appendChild(element('h3', 'Parameter evidence'));
      container.appendChild(claimList);
    }
    if ((coverage.uncovered_parameters || []).length) line(container, 'Unknown or uncovered parameters: ' + coverage.uncovered_parameters.join(', ') + '.');
    if (twin.staleness_note) line(container, 'Evidence currency: ' + twin.staleness_note);
    container.appendChild(element('h3', 'Observations and comparability'));
    if (!(twin.observations || []).length) line(container, 'No observations are available in this inventory.');
    for (const observation of twin.observations || []) {
      const detail = element('details');
      detail.appendChild(element('summary', label(observation.kind) + ' — ' + observation.date.label));
      line(detail, observation.value.text);
      line(detail, 'Reported metric: ' + observation.metric.description + '.');
      line(detail, observation.eligibility.eligible ? 'Metadata is eligible for comparison; no physical validation is asserted.' : 'Not eligible for a numeric validation comparison.');
      const blockers = element('ul');
      for (const reason of observation.eligibility.reasons) blockers.appendChild(element('li', reason));
      detail.appendChild(blockers);
      for (const ref of observation.sources || []) {
        const p = element('p'); sourceLink(p, sources.get(ref.source_id), ref.locator); detail.appendChild(p);
      }
      container.appendChild(detail);
    }
    for (const limitation of twin.limitations || []) line(container, 'Limitation: ' + limitation);
  }
  function attach(details) {
    let started = false;
    async function open() {
      if (!details.open || started) return;
      started = true;
      const content = element('div');
      content.className = 'model-evidence-content';
      content.setAttribute('role', 'status');
      content.textContent = 'Loading evidence inventory…';
      details.appendChild(content);
      const path = details.getAttribute('data-source') || '../data/model-evidence.json';
      const tid = details.getAttribute('data-twin') || new URLSearchParams(window.location.search).get('twin') || 'gb300-nvl72-hall';
      try {
        if (!requests.has(path)) requests.set(path, fetch(path).then(response => {
          if (!response.ok) throw new Error('Evidence unavailable');
          return response.json();
        }));
        const report = await requests.get(path);
        if (report.schema_version !== 1) throw new Error('Unsupported evidence inventory');
        content.textContent = '';
        content.removeAttribute('role');
        show(content, report, tid);
      } catch (_) {
        content.textContent = 'Evidence inventory could not be loaded. Coverage and physical validation remain unknown.';
      }
    }
    details.addEventListener('toggle', open);
    open();
  }
  function start() { document.querySelectorAll('details[data-model-evidence]').forEach(attach); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
}());
