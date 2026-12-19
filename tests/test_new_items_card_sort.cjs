// Offline checks of the New in HACS card's item order inside a category group.
// Browser rendering is verified separately against a test instance.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const elements = new Map();
const sandbox = {
  HTMLElement: class { attachShadow() { this.shadowRoot = { querySelector: () => null, querySelectorAll: () => [] }; } },
  customElements: { get: n => elements.get(n), define: (n, c) => elements.set(n, c) },
  window: { customCards: [] }, console: { info() {} },
  document: { createElement() { return { set textContent(v) { this.innerHTML = v; } }; } },
};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync('custom_components/custom_component_monitor/www/hacs-new-items-card.js', 'utf8'), sandbox);
// Top-level const/let live in the context's script scope, not on the sandbox.
const get = (expr) => vm.runInContext(expr, sandbox);
const sortItems = sandbox.hniSortItems;
const names = (rows) => rows.map((r) => r.name);

// The rows from the 2026-12-20 screenshot: same "1 day old" label, but three
// different scans, so three different first_seen timestamps.
const day = '2026-12-19T';
const batch = [
  { name: 'Solis Webcontrol', full_name: 'a/solis', first_seen: day + '10:00:00+00:00', age_days: 1, stars: 0, downloads: 0 },
  { name: 'TQ-Automation Energy Manager', full_name: 'a/tq', first_seen: day + '10:00:00+00:00', age_days: 1, stars: 0, downloads: 0 },
  { name: 'Gaskosten Manager', full_name: 'a/gas', first_seen: day + '04:00:00+00:00', age_days: 1, stars: 0, downloads: 1 },
  { name: 'Solar Shade Flow Card', full_name: 'a/shade', first_seen: day + '04:00:00+00:00', age_days: 1, stars: 0, downloads: 0 },
  { name: 'ChargePro Solar', full_name: 'a/charge', first_seen: day + '12:00:00+00:00', age_days: 1, stars: 1, downloads: 0 },
  { name: 'ABB B21/B23/B24 energy meter', full_name: 'a/abb', first_seen: '2026-12-17T09:00:00+00:00', age_days: 3, stars: 0, downloads: 0 },
  { name: 'BYD HVS/HVM Logger', full_name: 'a/byd', first_seen: '2026-12-17T09:00:00+00:00', age_days: 3, stars: 1, downloads: 6 },
];

// 1. The default is A-Z, and that is what the card uses when no sort is set.
assert.equal(get('HNI_DEFAULTS.sort'), 'name');
assert.deepEqual(names(sortItems(batch, get('HNI_DEFAULTS.sort'))), [
  'ABB B21/B23/B24 energy meter', 'BYD HVS/HVM Logger', 'ChargePro Solar', 'Gaskosten Manager',
  'Solar Shade Flow Card', 'Solis Webcontrol', 'TQ-Automation Energy Manager',
]);

// 2. Numbers by value, and case does not matter.
const numbered = [{ name: 'Card 10' }, { name: 'card 2' }, { name: 'Card 1' }, { name: 'alpha' }, { name: 'Beta' }];
assert.deepEqual(names(sortItems(numbered, 'name')), ['alpha', 'Beta', 'Card 1', 'card 2', 'Card 10']);

// 3. Same shown name: owner/repo decides, so the pair never swaps between renders.
const twins = [{ name: 'Twin', full_name: 'zed/twin' }, { name: 'Twin', full_name: 'abe/twin' }];
assert.deepEqual(sortItems(twins, 'name').map((r) => r.full_name), ['abe/twin', 'zed/twin']);

// 4. A row with no display name falls back to owner/repo rather than sorting first.
assert.deepEqual(sortItems([{ full_name: 'm/middle' }, { name: 'Zulu' }, { name: 'Alpha' }], 'name')
  .map((r) => r.name || r.full_name), ['Alpha', 'm/middle', 'Zulu']);

// 5. Most stars / Most downloads still sort descending, ties A-Z with numbers by value.
assert.deepEqual(names(sortItems(batch, 'stars')).slice(0, 2), ['BYD HVS/HVM Logger', 'ChargePro Solar']);
assert.deepEqual(names(sortItems(batch, 'downloads')).slice(0, 3), ['BYD HVS/HVM Logger', 'Gaskosten Manager', 'ABB B21/B23/B24 energy meter']);
assert.deepEqual(names(sortItems([{ name: 'X 10', stars: 5 }, { name: 'X 9', stars: 5 }], 'stars')), ['X 9', 'X 10']);

// 6. Newest first is unchanged: exact first-seen time, newest at the top.
assert.deepEqual(names(sortItems(batch, 'newest')), [
  'ChargePro Solar', 'Solis Webcontrol', 'TQ-Automation Energy Manager', 'Gaskosten Manager',
  'Solar Shade Flow Card', 'ABB B21/B23/B24 energy meter', 'BYD HVS/HVM Logger',
]);

// 7. The editor offers Name (A-Z) first, and keeps the other three choices.
const sortField = get('HNI_EDITOR_SCHEMA').find((f) => f.name === 'sort');
assert.deepEqual(Array.from(sortField.selector.select.options, (o) => o.value), ['name', 'newest', 'stars', 'downloads']);
assert.equal(sortField.selector.select.options[0].label, 'Name (A–Z)');

// 8. A card saved with the default stores no sort key, so it follows the default.
assert.equal('sort' in get('_hniPrune({ sort: "name" })'), false);
assert.equal(get('_hniPrune({ sort: "newest" })').sort, 'newest');

console.log('New in HACS item order checks passed');
