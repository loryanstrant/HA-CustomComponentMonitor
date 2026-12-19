// 1.23.3: Home Assistant 2026.12's release-notes object and brands-token logos.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const elements = new Map();
const sandbox = {
  HTMLElement: class { attachShadow() { this.shadowRoot = { querySelector: () => null, querySelectorAll: () => [] }; } },
  customElements: { get: n => elements.get(n), define: (n, c) => elements.set(n, c) },
  window: { customCards: [] }, console: { info() {} },
  document: { createElement() { return { set textContent(v) { this.innerHTML = v.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); } }; } },
  setTimeout, clearTimeout, setInterval, clearInterval, Promise, Date,
};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync('custom_components/custom_component_monitor/www/update-action-tracker-card.js', 'utf8'), sandbox);
const run = (code) => vm.runInContext(code, sandbox);

(async () => {
  /* -- Release notes ------------------------------------------ */
  const parse = run('uatParseReleaseNotes');
  let rn = parse({ release_notes: '## Fixed\n- a bug', messages: [{ severity: 'warning', message: 'Restart <needed>' }] });
  assert.equal(rn.notes, '## Fixed\n- a bug');
  assert.equal(rn.messages.length, 1);
  assert.equal(parse({ release_notes: null, messages: [] }).notes, '_No release notes available._');
  assert.equal(parse({ release_notes: '   ' }).notes, '_No release notes available._');
  assert.equal(parse(null).notes, '_No release notes available._');
  // New shape only (owner's decision): a bare string is not read as notes.
  assert.equal(parse('old string').notes, '_No release notes available._');
  // Malformed messages are dropped rather than rendered as blanks.
  assert.equal(parse({ release_notes: 'x', messages: [null, {}, { message: 'ok' }] }).messages.length, 1);

  const msgs = run('uatMessagesHtml')([{ severity: 'warning', message: 'Restart <needed>' }, { severity: 'error', message: 'e' }, { severity: 'whatever', message: 'n' }]);
  assert.match(msgs, /ha-alert-warning[^>]*><strong>Warning:<\/strong> Restart &lt;needed&gt;/);
  assert.match(msgs, /ha-alert-error[^>]*><strong>Error:<\/strong> e/);
  assert.match(msgs, /ha-alert-info[^>]*><strong>Note:<\/strong> n/);

  /* -- Rendering through the card ------------------------------ */
  const card = new (elements.get('update-action-tracker-card'))();
  const states = {
    'sensor.hacs_updates': { state: '2', attributes: { component_provider: 'marketplace' } },
    'update.brand': { state: 'on', attributes: { friendly_name: 'Brand update', entity_picture: '/api/brands/integration/brand/icon.png' } },
    'update.other': { state: 'on', attributes: { friendly_name: 'Other update', entity_picture: 'https://example.com/x.png?a=1' } },
  };
  let tokenCalls = 0;
  let nextToken = null;
  card._hass = { states, callWS: async (msg) => {
    if (msg.type === 'entity/source') return { 'update.brand': { domain: 'marketplace' }, 'update.other': { domain: 'hacs' } };
    if (msg.type === 'update/release_notes') return { release_notes: '**Bold** notes', messages: [{ severity: 'warning', message: 'Heads up' }] };
    if (msg.type === 'brands/access_token') { tokenCalls++; if (tokenCalls === 1) throw Error('not ready'); return { token: nextToken }; }
    throw Error('unexpected ' + msg.type);
  } };

  // No token yet: the brands logo is the grey box icon, the other is untouched.
  await card._doRender();
  let html = card.shadowRoot.innerHTML;
  assert.doesNotMatch(html, /api\/brands/);
  assert.match(html, /<ha-icon class="entity-icon" icon="mdi:package-variant">/);
  assert.match(html, /src="https:\/\/example.com\/x.png\?a=1"/);

  // Release notes: the object is read, never printed as [object Object].
  card._expandedEntity = 'update.brand';
  await card._fetchReleaseNotes('update.brand');
  await card._doRender();
  html = card.shadowRoot.innerHTML;
  assert.doesNotMatch(html, /object Object/);
  assert.match(html, /<strong>Bold<\/strong> notes/);
  assert.ok(html.indexOf('Heads up') < html.indexOf('Bold'), 'messages come above the notes');
  // A failed fetch still says so.
  card._releaseNotes = {};
  const ws = card._hass.callWS;
  card._hass.callWS = async () => { throw Error('down'); };
  await card._fetchReleaseNotes('update.brand');
  await card._doRender();
  assert.match(card.shadowRoot.innerHTML, /Could not load release notes/);
  card._hass.callWS = ws;
  card._expandedEntity = null;

  // Token arrives (after one failed try): the logo gets ?token= and the card re-renders itself.
  nextToken = 'tok/1';
  const brands = run('uatBrands');
  const rendered = [];
  const realRender = card._doRender.bind(card);
  card._doRender = async () => { rendered.push(1); return realRender(); };
  await card._ensureBrandsToken();
  assert.equal(brands.token, 'tok/1');
  assert.ok(tokenCalls >= 2, 'retried after the first failure');
  assert.equal(rendered.length, 1, 'a new token re-renders the card');
  await new Promise((r) => setTimeout(r, 0));
  html = card.shadowRoot.innerHTML;
  assert.match(html, /src="\/api\/brands\/integration\/brand\/icon.png\?token=tok%2F1"/);
  assert.match(html, /src="https:\/\/example.com\/x.png\?a=1"/);

  // Fresh token: no refetch, no re-render.
  await card._ensureBrandsToken();
  assert.equal(rendered.length, 1);
  const callsBefore = tokenCalls;

  // Old token: refetched, and the new one re-renders.
  brands.fetchedAt = Date.now() - 21 * 60 * 1000;
  nextToken = 'tok2';
  await card._ensureBrandsToken();
  assert.equal(tokenCalls, callsBefore + 1);
  assert.equal(rendered.length, 2);
  await new Promise((r) => setTimeout(r, 0));
  assert.match(card.shadowRoot.innerHTML, /icon.png\?token=tok2"/);

  // A logo that failed to load stays the grey box icon for that address.
  card._brokenPics.add('/api/brands/integration/brand/icon.png?token=tok2');
  await realRender();
  assert.doesNotMatch(card.shadowRoot.innerHTML, /api\/brands/);

  // A new token clears the remembered failures, so the logo is tried again.
  brands.fetchedAt = Date.now() - 21 * 60 * 1000;
  nextToken = 'tok3';
  await card._ensureBrandsToken();
  await new Promise((r) => setTimeout(r, 0));
  assert.equal(card._brokenPics.size, 0);
  assert.match(card.shadowRoot.innerHTML, /icon.png\?token=tok3"/);

  // The 5-minute check starts with the card and stops when it leaves the page.
  card.connectedCallback();
  assert.ok(card._brandsTimer);
  card.disconnectedCallback();
  assert.equal(card._brandsTimer, null);

  // A card that left the page does not re-render when a token lands.
  card.isConnected = false;
  brands.fetchedAt = 0;
  nextToken = 'tok4';
  const before = rendered.length;
  await card._ensureBrandsToken();
  assert.equal(rendered.length, before);
  card.isConnected = true;

  // The unavailable screen counts as rendered, so it is not redrawn on each check.
  states['sensor.hacs_updates'].state = 'unavailable';
  await realRender();
  const r2 = rendered.length;
  await card._ensureBrandsToken();
  assert.equal(rendered.length, r2);
  states['sensor.hacs_updates'].state = '2';

  // The src helper: only /api/brands/ addresses are touched, and existing queries are kept.
  brands.token = 'tok2';
  const src = run('uatBrandsSrc');
  assert.equal(src(''), '');
  assert.equal(src('/local/x.png'), '/local/x.png');
  assert.equal(src('/api/brands/hardware/x.png?dark=1'), '/api/brands/hardware/x.png?dark=1&token=tok2');
  brands.token = null;
  assert.equal(src('/api/brands/hardware/x.png'), '');

  console.log('Release-notes object, HA messages and brands-token logo checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
