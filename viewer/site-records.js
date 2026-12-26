'use strict';
// Dossiers are separate from the modeled geometry and are loaded only on request.
(() => {
  const button = document.getElementById('open-records');
  const dialog = document.getElementById('site-records');
  const content = document.getElementById('records-content');
  const categories = {zoning: 'Zoning & site approvals', air: 'Air & equipment permits',
    water: 'Water, sewer & stormwater', power: 'Power & utility agreements', compliance: 'Compliance & enforcement history'};
  const evidence = {'primary-reviewed': 'Primary source reviewed', 'prior-review': 'Earlier research; recheck pending', 'reported-lead': 'Source lead; verification needed'};
  const el = (tag, text, cls) => {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  };
  const link = (label, url) => {
    const a = el('a', label);
    if (/^https:\/\//.test(url)) { a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer'; }
    return a;
  };
  const section = (title, open = false) => {
    const d = el('details'); d.open = open; d.append(el('summary', title)); return d;
  };
  function history(m) {
    const d = section('Construction imagery over time', true);
    if (!m || !m.frames.length) {
      d.append(el('p', 'No reviewed dated imagery yet. A current basemap is not evidence of the construction date.'));
      return d;
    }
    const frames = [...m.frames].sort((a,b) => a.acquired.localeCompare(b.acquired));
    d.append(el('p', 'Same area at each date, north up. Sentinel-2 pixels are 10 m: useful for major land and building changes, not individual equipment or proof of operation.'));
    const controls = el('div', undefined, 'history-controls');
    const label = el('label', 'Observation date '); label.htmlFor = 'history-date';
    const select = el('select'); select.id = 'history-date';
    frames.forEach((f, i) => { const o = el('option', f.acquired.slice(0,10)); o.value = i; select.append(o); });
    const compareLabel = el('label'); const check = el('input'); check.type = 'checkbox'; check.checked = true;
    compareLabel.append(check, document.createTextNode(' Compare with earliest image'));
    controls.append(label,select,compareLabel); d.append(controls);
    const grid = el('div', undefined, 'history-grid');
    function figure(f, prefix) {
      const fig = el('figure');
      const img = el('img'); img.src = '../' + f.image; img.loading = 'lazy'; img.width = m.size_px; img.height = m.size_px;
      img.alt = `${prefix}: satellite context for this site, acquired ${f.acquired.slice(0,10)}; north up`;
      img.onerror = () => { img.replaceWith(el('p', 'Image unavailable. Use the source record below.')); };
      const cap = el('figcaption', prefix + ' · ' + f.acquired.slice(0,10) + ' UTC');
      const source = el('p', undefined, 'sub');
      source.append(link('Source scene & metadata', f.item_url), document.createTextNode(` · crop cloud/shadow/snow/no-data ${f.crop_obscured_percent}%`));
      fig.append(img,cap,source); return fig;
    }
    const draw = () => {
      const i = Number(select.value);
      grid.replaceChildren();
      if (check.checked && i !== 0) grid.append(figure(frames[0], 'Earlier context'));
      grid.append(figure(frames[i], 'Selected observation'));
    };
    select.value = frames.length - 1; select.onchange = draw; check.onchange = draw; draw(); d.append(grid);
    d.append(el('p', `${m.attribution} Retrieved ${m.retrieved}. Crop width ${Math.round(m.bounds_m[2]-m.bounds_m[0])} m; the twin origin is at image center.`, 'sub'));
    d.append(el('p', m.selection, 'sub'));
    if (m.gaps.length) d.append(el('p', m.gaps.join(' '), 'record-gap'));
    return d;
  }
  let loaded = false;
  button.onclick = async () => {
    dialog.showModal();
    if (loaded) return;
    content.replaceChildren(el('p', 'Loading public records…'));
    try {
      let data = window.SITE_RECORDS;
      if (!data) {
        const response = await fetch('../data/site-records.json');
        if (!response.ok) throw new Error('Records request failed');
        data = await response.json();
      }
      const tid = new URLSearchParams(location.search).get('twin') || 'gb300-nvl72-hall';
      const site = data.sites[tid];
      content.replaceChildren();
      if (!site) {
        content.append(el('p', 'This is a reference design, not a specific permitted site. Site zoning, utility agreements and construction imagery are not applicable. Equipment and layout assumptions remain in the model and its studies.'));
      } else {
        content.append(el('p', site.coverage, 'record-gap'), el('p', 'Records reviewed ' + site.reviewed + '. Document dates below are separate from review dates.', 'sub'));
        for (const [key,title] of Object.entries(categories)) {
          const records = site.records.filter(r => r.category === key);
          const s = section(`${title} · ${records.length} record${records.length === 1 ? '' : 's'}`);
          for (const r of records) {
            const article = el('article', undefined, 'record');
            const h = el('h3'); h.append(link(r.title, r.url));
            article.append(h, el('p', r.status, 'record-status'),
              el('p', `${r.authority} · ${r.document_date || 'Document date unknown'} · ${evidence[r.evidence]}`, 'sub'),
              el('p', r.summary), el('p', 'Applies to: ' + r.scope), el('p', 'Model implication: ' + r.model_use),
              el('p', `${r.locator} · source checked ${r.accessed}`, 'sub'));
            s.append(article);
          }
          s.append(el('p', 'Still needed: ' + site.gaps[key], 'record-gap')); content.append(s);
        }
        content.append(history(site.imagery));
        const download = el('a','Download this site’s records (JSON)');
        download.href = '#';
        download.download = tid + '-records.json';
        download.onclick = (e) => {
          e.preventDefault();
          const url = URL.createObjectURL(new Blob([JSON.stringify(site,null,2)], {type:'application/json'}));
          const tmp = document.createElement('a');
          tmp.href = url; tmp.download = tid + '-records.json';
          document.body.append(tmp); tmp.click(); tmp.remove();
          setTimeout(() => URL.revokeObjectURL(url), 1000);
        };
        content.append(download);
      }
      loaded = true;
    } catch (e) {
      content.replaceChildren(el('p', 'Records could not be loaded. Close and reopen to retry.'));
    }
  };
  document.getElementById('close-records').onclick = () => dialog.close();
})();
