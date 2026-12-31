# Home Assistant Custom Component Monitor

[![HACS](https://img.shields.io/badge/HACS-Custom-41BDF5?style=flat-square)](https://github.com/hacs/integration)
[![Release](https://img.shields.io/github/v/release/loryanstrant/HA-CustomComponentMonitor?style=flat-square)](https://github.com/loryanstrant/HA-CustomComponentMonitor/releases)
[![Release date](https://img.shields.io/github/release-date/loryanstrant/HA-CustomComponentMonitor?style=flat-square)](https://github.com/loryanstrant/HA-CustomComponentMonitor/releases)
[![Downloads](https://img.shields.io/github/downloads/loryanstrant/HA-CustomComponentMonitor/total?style=flat-square)](https://github.com/loryanstrant/HA-CustomComponentMonitor/releases)
[![License](https://img.shields.io/github/license/loryanstrant/HA-CustomComponentMonitor?style=flat-square)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/loryanstrant/HA-CustomComponentMonitor?style=flat-square)](https://github.com/loryanstrant/HA-CustomComponentMonitor/commits)
[![Stars](https://img.shields.io/github/stars/loryanstrant/HA-CustomComponentMonitor?style=flat-square)](https://github.com/loryanstrant/HA-CustomComponentMonitor/stargazers)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=loryanstrant&repository=HA-CustomComponentMonitor&category=integration)

A Home Assistant custom integration that monitors your HACS installation for unused custom components, themes, and frontend resources — and now also helps you manage HACS updates that need follow-up action.

<p align="center"><img width="256" height="256" alt="icon" src="https://github.com/user-attachments/assets/3ae6431f-b649-47df-bc9c-181e3c4fb63f" /></p>

## Overview

Home Assistant allows the installation of custom components such as dashboards/cards, themes, and integrations via the Home Assistant Community Store (HACS). Many of these are left unused over time, and HACS updates can include release notes, breaking changes, or new features that you want to review later.

**Custom Component Monitor** creates sensors that list all HACS-installed custom components and identifies whether they are actually being used (configured integrations, active themes, referenced frontend resources). It includes a custom Lovelace card to visualise everything at a glance.

From v1.3.0, it also includes the former **HACS Update Action Tracker** functionality under the same `custom_component_monitor` domain. One integration now provides:

- the Custom Component Monitor dashboard card
- the HACS Update Action Tracker dashboard card
- the Recently installed but unused dashboard card
- a persistent `todo.hacs_update_actions` to-do list
- the `custom_component_monitor.update_and_action` service

From v1.10.0, the Update Action Tracker can optionally use AI to **summarise and categorise** each pending update (see [AI update summaries & categories](#ai-update-summaries--categories)).

## HACS and Marketplace compatibility (v1.18.0)

The same integration supports legacy HACS and Home Assistant Marketplace. It follows
Marketplace when that integration is configured, and never falls back to retired HACS
files while Marketplace is starting or unavailable. Legacy HACS continues to use its
version-six repository store.

Existing sensor IDs, service names and card types intentionally keep their HACS names,
so dashboards and automations need no migration. Installation dates, AI caches, review
history and to-do items keep their existing local stores. The sensors expose
`component_provider` (`hacs` or `marketplace`) for diagnostics.

Pending updates and bulk-update actions recognize entities owned by either store, never
core or unrelated integrations. Dismiss, automatic country hides and Restore write only
the selected repositories through the active store's own persistence handler. Install
links open the active store's repository screen; they do not download anything directly.

If the selected store is unreadable, disabled or incompatible and there is no earlier scan
to fall back on, the sensors and cards show **Unavailable**, not zero or "up to date".
From v1.20.0, when there *is* an earlier scan the cards keep showing it and mark it
**Stale** instead — see [When a scan fails](#when-a-scan-fails-v1200). Check the store
integration, then use **Scan now** to request a scan. A failed scan never resets saved
local history.

Marketplace runtime and review-writing interfaces are private and guarded, checked
against HA 2026.11.0. Future contract changes need compatibility verification rather than
silently accepting an empty snapshot. New-item review can still be disabled in the options.

## When a scan fails (v1.20.0)

A failed scan no longer blanks your cards. Up to v1.19.0 any scan error took all six
sensors unavailable, so every card switched to its "no data" branch and the counts you
already had disappeared. From v1.20.0 the last good scan stays on screen, marked:

> ◐ **Stale** — showing the last good scan from 2 hours ago. The newest scan failed: HACS is starting; component data will retry automatically.

The three cards with a header badge row also show a small **Stale** badge beside the
count. The mark is a drawn half-filled shape paired with the word, so nothing depends on
telling colours apart.

Three rules bound it:

- **A cold start still shows Unavailable.** If the first scan after a restart fails there
  is no earlier data to be stale about. The two states are never shown together.
- **Stale data expires after 24 hours.** Past that the sensors go unavailable and the
  cards show **Unavailable**, because "these numbers are from last week" is worse than an
  honest blank.
- **The retry backs off** — 30 seconds, 1 minute, 2 minutes, doubling up to the ordinary
  hourly scan — and resets to normal the moment a scan succeeds. The error is logged once
  per distinct message rather than on every retry.

Every sensor carries the detail, so an automation can notify you (see
[Sensor Attributes](#sensor-attributes)). `store_status` is the quickest way to tell whose
fault it is: a `stage` of `startup` with `starting: true` long after Home Assistant came
up is your store integration failing to finish its own startup, not the monitor. That is
what [#114](https://github.com/loryanstrant/HA-CustomComponentMonitor/issues/114) was —
HACS 2.0.5 can get stuck reporting itself as starting for the whole time Home Assistant is
up, while its repository file on disk is complete and correct. v1.20.0 reads that file and
judges the data rather than the status flag, so the monitor keeps working through it; a
Home Assistant restart clears the HACS side, and Home Assistant 2026.11's built-in
Marketplace replaces the version this happens on.

## Screenshots

### Custom Component Monitor card

The CCM card supports section filtering. Summary totals are calculated from the sections selected in that specific card, so an integrations-only card shows integration totals rather than the global HACS total.

**Integrations only**

<img width="298" alt="Custom Component Monitor card showing only integrations" src="docs/images/ccm-integrations.png" />

**Integrations + themes**

<img width="298" alt="Custom Component Monitor card showing integrations and themes" src="docs/images/ccm-integrations-themes.png" />

### HACS Update Action Tracker card

Screenshots below are from the original Update Action Tracker repository and show the card, generated to-do item, and to-do item details.

**List of components to update**

<img width="494" alt="HACS Update Action Tracker card with pending updates" src="docs/images/update-action-tracker-card.png" />

**Item added to to-do list**

<img width="861" alt="HACS update action item in Home Assistant to-do list" src="docs/images/update-action-todo-list.png" />

**To-do item details**

<img width="564" alt="HACS update action to-do item details with release notes" src="docs/images/update-action-todo-details.png" />

### AI update summaries & categories

When AI categorisation is enabled (v1.10.0+), each pending update gains category badges, and the card offers category filtering and a sort-by-category toggle. Expanding a row shows a one-line AI summary above the release notes.

**Category badges, filter, and sort**

<img width="440" alt="HACS Update Action Tracker card with AI category badges, category filter chips, and a sort toggle" src="docs/images/update-tracker-ai-overview.png" />

**Expanded row with AI summary**

<img width="440" alt="Expanded update row showing the AI summary above the release notes" src="docs/images/update-tracker-ai-expanded.png" />

**Enabling it in the integration options**

<img width="520" alt="Custom Component Monitor options dialog showing the AI categorisation toggle and AI entity picker" src="docs/images/options-ai-categorisation.png" />

### Update selected

When you filter the list (by component type or AI category), the bulk button becomes **"Update selected (N)"** and installs only the visible updates — e.g. filter to **Cards** and update just those, leaving integrations (which need a restart) for later. With no filter active it stays **"Update all (N)"**.

<img width="440" alt="HACS Update Action Tracker filtered to Cards, with an Update selected (2) button" src="docs/images/update-tracker-update-selected.png" />

## Features

### Custom Component Monitor

- 🔍 **HACS Discovery**: Scans your HACS repositories for all installed custom components
- 📊 **Usage Analysis**: Determines which custom components are actually being used
  - **Integrations**: Checks `core.config_entries` for configured HACS domains
  - **Themes**: Scans Lovelace dashboard configs and HA theme settings for active themes
  - **Frontend Cards**: Matches `custom:` card types in dashboards against installed HACS plugins
- 🔔 **HACS Update Count**: `sensor.hacs_updates` reports how many HACS components have a pending update — ideal for conditional cards and automations
- 📈 **Long-term Statistics**: from v1.9.0 the count sensors declare `state_class: measurement` and a unit, so History renders them as proper graphs and Home Assistant keeps long-term statistics
- 🃏 **Dashboard Card**: Built-in Lovelace card with collapsible sections (optionally collapsed by default), an icon-based sort toggle, and section filtering
- 🧮 **Section-aware Summary Totals**: Installed, used, and unused counts are calculated from the selected card sections
- 🏷️ **Repository Links**: Direct links to each component's repository
- 📅 **Installation Tracking**: Shows how long each component has been installed
- ⚡ **Real-time Updates**: Hourly scans to reflect configuration changes
- ◐ **Honest when a scan fails**: all four cards keep the last good counts and mark them **Stale**, with when they were collected and why the newest scan failed, instead of going blank — see [When a scan fails](#when-a-scan-fails-v1200)

### HACS Update Action Tracker

- 📋 **Smart Update Card**: Lists pending HACS integration updates with Skip, Update, and Update & Action buttons
- 🚀 **Update All / Update Selected**: One button to install every pending HACS update — or, when the list is filtered (by component type or AI category), just the visible ones (e.g. update all Cards without touching integrations that need a restart). Also exposed as the `update_all` service with an optional `entity_ids` subset
- 🛑 **Home Assistant compatibility check**: Updates that need a newer Home Assistant than you're running are identified from the component's own HACS manifest, **hidden by default**, and can't be installed from the card or this integration's services. Reveal them with **Show incompatible**; every listed update states its requirement as ● met / ◐ needs a newer Home Assistant / ○ unknown, in shapes and words
- 📝 **Expandable Release Notes**: Fetches release notes directly from Home Assistant update entities
- 🔗 **Release Links**: Links to the GitHub release page when provided by the update entity
- 🔄 **Real-time Progress Tracking**: Shows installation progress and disables action buttons during active updates
- ✅ **Todo List Integration**: Update & Action installs the update and creates a to-do item with release notes
- 🤖 **AI Summaries & Categories (optional)**: Use a Home Assistant AI Task entity *or* a Conversation agent to label each pending update (Bug fixes, New features, Documentation, Translations, Breaking changes, Dependencies, Other) and write a one-line summary. Generation runs in the background and only ever touches updates that don't already have a summary
- ✨ **Generate Summaries Button**: A card button (and the `generate_summaries` service) to fill in any missing AI summaries on demand, without waiting for the next hourly scan
- 🏷️ **Category Badges, Filter & Sort**: Filter the card by category and sort by category; badges are text labels (readable without relying on colour)
- 🎨 **Polished UI**: Includes a visual editor for the update card title and matches your Home Assistant theme

### Languages

The settings, actions and sensor units are available in English, German and Dutch, and follow
the language Home Assistant is set to. Sensor names and the four dashboard cards are in
English only.

## Installation

**Requires Home Assistant 2026.12 or newer** (from v1.23.3). The HACS Update Tracker card reads release notes and logos the way Home Assistant 2026.12 serves them. On an older Home Assistant, stay on v1.23.2.

### HACS (Recommended)

1. Open HACS in your Home Assistant instance
2. Go to **Integrations**
3. Click the three dots menu and select **Custom repositories**
4. Add `https://github.com/loryanstrant/HA-CustomComponentMonitor` as repository
5. Set category to **Integration**
6. Click **Add**
7. Find **Custom Component Monitor** in the integration list and install it
8. Restart Home Assistant
9. Go to **Settings → Devices & services**
10. Click **+ Add Integration** and search for **Custom Component Monitor**
11. Press **Submit** to complete the installation
12. Restart Home Assistant again so both Lovelace cards are copied and registered
13. Force refresh your browser if the cards do not appear immediately

Or replace steps 1–6 with this:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=loryanstrant&repository=HA-CustomComponentMonitor&category=integration)

### Manual Installation

1. Download the latest release from the [releases page](https://github.com/loryanstrant/HA-CustomComponentMonitor/releases)
2. Extract the contents
3. Copy the `custom_components/custom_component_monitor` directory to your Home Assistant `custom_components` directory
4. Restart Home Assistant
5. Add the integration via **Settings → Devices & services**
6. Restart Home Assistant again so both card resources are staged and registered

## Entities

The integration creates six sensors and one to-do entity:

| Entity | Description |
|--------|-------------|
| `sensor.hacs_installed_components` | Total count of all HACS-installed components with full metadata |
| `sensor.unused_custom_integrations` | Count and details of unused custom integrations |
| `sensor.unused_custom_themes` | Count and details of unused custom themes |
| `sensor.unused_frontend_resources` | Count and details of unused frontend cards/plugins |
| `sensor.hacs_updates` | Count of HACS-installed components with a pending update, with details of each |
| `sensor.hacs_new_items` | Count of new, not-yet-installed HACS repositories worth reviewing, grouped by category (v1.15.0+; can be switched off in the options) |
| `todo.hacs_update_actions` | Persistent to-do list for HACS updates installed with follow-up actions |

### Sensor Attributes

Every sensor provides (v1.20.0 — see [When a scan fails](#when-a-scan-fails-v1200)):

- `component_provider` — which store is being read, `hacs` or `marketplace`
- `data_stale` — `true` while the newest scan failed and the values shown are from an earlier one
- `last_successful_scan` — when the data currently shown was actually collected
- `scan_error` — why the newest scan failed, or `null` when it didn't
- `store_status` — the store's own view of itself: `provider`, `loaded`, `disabled`, `stage`, `starting`
- `last_scan` — when the data shown was collected; a failed scan leaves it where it was, so it matches `last_successful_scan`

Each unused sensor also provides:

- `total_components` — total installed in that category
- `used_components` — count of components in active use
- `unused_components` — list of unused items with name, version, repository URL, days installed, and category-specific metadata (domain, card type, theme variants)

The `sensor.hacs_updates` sensor provides:

- `updates` — list of components with a pending update, each with `name`, `type`, `repository`, `current_version`, `available_version`, `entity_id` (the matching HACS `update.*` entity, when one is known), and `ha_requirement` (v1.19.0 — see below)
- `updates_blocked` — how many pending updates declare a minimum Home Assistant version newer than the one you are running (v1.19.0)
- `updates_unknown_requirement` — how many pending updates declare nothing usable, so their requirement can't be determined (v1.19.0)
- `ai_enabled` — whether AI summaries are switched on and pointed at an entity
- `ai_pending` — how many pending updates are still missing an AI summary
- `ai_in_progress` — `true` while a summary generation run is under way
- `ai_last_error` — the last AI failure message, or `null` when the last run was clean
- `ai_last_run` — timestamp of the last generation run

`ha_requirement` is an object describing that update's Home Assistant requirement (see [Home Assistant compatibility](#home-assistant-compatibility-v1190)):

```yaml
ha_requirement:
  state: blocked        # met | blocked | unknown
  required: "2026.11.0" # what the component declares, or null
  installed: "2026.10.4"
  reason: null          # not_declared | unreadable | ha_unreadable, or null when state is met/blocked
```

Because its state is a simple count, you can show a card or trigger an automation only when updates exist — for example with a conditional card on `sensor.hacs_updates` being above `0`, mirroring how you might gate the unused-components card on the unused sensors.

### To-do Entity

The `todo.hacs_update_actions` entity supports:

- creating items manually or via the `update_and_action` service
- updating item status when you've reviewed changes
- deleting items
- viewing descriptions with release notes

Items persist across Home Assistant restarts using local storage.

## Dashboard Cards

The integration automatically registers four Lovelace cards:

| Card type | Purpose |
|-----------|---------|
| `custom:custom-component-monitor-card` | Shows installed/used/unused HACS components by category |
| `custom:update-action-tracker-card` | Shows pending HACS updates with Skip, Update, and Update & Action buttons |
| `custom:recently-installed-unused-card` | Shows HACS components installed within a recent window (default 30 days) that are still unused |
| `custom:hacs-new-items-card` | Shows new HACS repositories grouped by category, with foreign-country items hidden and bulk dismiss |

### Custom Component Monitor Card

#### Via UI

1. Edit a dashboard → **Add Card**
2. Search for **Custom Component Monitor**
3. Configure the title, which components to list, sort order and visible sections

![The Custom Component Monitor card editor](docs/images/card-editor-monitor.png)

#### Via YAML

```yaml
type: custom:custom-component-monitor-card
title: Custom Component Monitor
```

#### Card Configuration

Every option below is available in the visual editor — no YAML required.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `title` | string | `Custom Component Monitor` | Card title. Leave it blank in the editor to follow the default |
| `show` | string | `unused` | Which components to list: `unused`, `all`, or `used` |
| `sort` | string | `name` | Default sort order: `name` or `days` |
| `sections` | list | `["integrations", "themes", "frontend"]` | Which sections to display |
| `collapsed_by_default` | boolean | `false` | Start with every section collapsed; users can still expand them |

#### Examples

**Show everything (default):**

```yaml
type: custom:custom-component-monitor-card
title: Unused Components
```

**Only unused integrations:**

```yaml
type: custom:custom-component-monitor-card
title: Integrations
sections:
  - integrations
```

**Integrations and themes:**

```yaml
type: custom:custom-component-monitor-card
title: Integrations + Themes
sections:
  - integrations
  - themes
```

**Themes and frontend, sorted by days installed:**

```yaml
type: custom:custom-component-monitor-card
title: Themes & Cards
sort: days
sections:
  - themes
  - frontend
```

**Compact card with all sections collapsed by default:**

```yaml
type: custom:custom-component-monitor-card
title: Unused Components
collapsed_by_default: true
```

#### Card Features

- **Summary bar** showing installed / used / unused counts for the selected sections only
- **Collapsible sections** that remember their open/closed state, with an optional `collapsed_by_default` start state
- **Icon sort toggle** in the header (A→Z for name, calendar for days installed) that keeps the card width stable
- **Section filtering** to show only the categories you care about
- **Repository links** for each unused component
- **Visual config editor** for all options

### HACS Update Action Tracker Card

#### Via UI

1. Edit a dashboard → **Add Card**
2. Search for **HACS Update Action Tracker**
3. Optionally customise the title and which filter the card opens on
4. Save

![The HACS Update Action Tracker card editor](docs/images/card-editor-update-tracker.png)

The category field only appears once AI categorisation is enabled in the integration.

#### Via YAML

```yaml
type: custom:update-action-tracker-card
title: HACS Update Tracker
```

#### Card Configuration

Every option below is available in the visual editor — no YAML required.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `title` | string | `HACS Update Tracker` | Card title. Leave it blank in the editor to follow the default |
| `default_filter` | string | `all` | Initial component-type filter: `integration`, `card`, `theme`, or `other` |
| `default_category_filter` | string | `all` | Initial AI-category filter (e.g. `Bug fixes`). The editor only offers this field once AI categorisation is enabled in the integration |

#### Card Features

- Lists pending HACS integration updates
- Shows component icon, current version, and available version
- Provides **Skip**, **Update**, and **Update & Action** buttons
- Offers a context-aware bulk button (with a confirmation): **Update all (N)** normally, **Update selected (N)** when the list is filtered, or **Update N of M** when some listed updates are out of scope — installing only the visible, installable updates, so you can update no-restart items (Cards/Themes) without touching integrations
- Displays a pending count badge, **None installable** when every pending update needs a newer Home Assistant, or **Up to date** when clear
- Shows a **Stale** badge and notice when the newest scan failed, rather than dropping the list it already had (v1.20.0)
- Holds back updates that need a newer Home Assistant, and states every listed update's requirement — see [Home Assistant compatibility](#home-assistant-compatibility-v1190)
- Fetches and renders release notes with basic Markdown support
- Shows progress while updates are installing
- Filter chips by component type, and (when AI categorisation is enabled) by category, plus a sort-by-category toggle

#### Home Assistant compatibility (v1.19.0)

Some component updates need a newer Home Assistant than you're running. The component declares that minimum in its own HACS manifest — but nothing showed it to you beforehand, so an install either failed with no visible reason or (as with Microsoft 365 — Calendar) went ahead and had to be rolled back by hand. (HACS's own install gate has the same blind spot described below, via an upstream fix that has never shipped in a release — so HACS will not reliably stop that install either.)

The card now reads that declared minimum for every pending update and compares it with your Home Assistant version. Each update is one of three things:

| | State | What the card does |
|---|---|---|
| ● | **Met** — the declared minimum is satisfied | Lists it normally. The row says `Needs Home Assistant 2025.6.0 — you have it` |
| ◐ | **Needs a newer Home Assistant** | **Hidden by default.** The header shows `◐ N incompatible` and a **Show incompatible** switch reveals them, dimmed and marked. A revealed row has **no Update button at all** — only **Skip**, and a line saying `Installing is blocked until Home Assistant is 2026.11.0 or newer.` |
| ○ | **Requirement unknown** — nothing usable declared, or (from v1.21.0) the offered version's manifest could not be read this scan | Stays listed, labelled `Requirement unknown` when nothing was declared and `Requirement couldn't be checked` when the read failed, and **never called compatible** either way. From v1.23.0 it installs in one click, from the row or from the bulk button, with the explanation still shown — v1.19.0 to v1.22.0 required a tick on the row first |

The three marks are drawn shapes paired with words, so nothing depends on being able to tell colours apart.

**In v1.19.0 and v1.20.0 this requirement could be wrong, in either direction.** HACS keeps exactly one `hacs.json` snapshot per repository, with no record of which release it describes — so a newly-offered update inherited the *installed* version's requirement rather than its own, which reads as too lenient when a release raises its minimum and too strict in the rarer case of one lowering it. From v1.21.0 the requirement is re-read from the **offered** version's own `hacs.json`, fetched from that exact tag; a read that fails reports `Requirement couldn't be checked` rather than keeping a stale answer. See [How HACS Updates works](#hacs-updates) for the mechanism.

**The bulk button names its own scope.** It reads **Update all (5)** only when it really will install all five; **Update N of M** when some listed updates are out of scope, with a line beside it breaking down why (`◐ 1 blocked · ○ 2 with an unknown requirement`). From v1.23.0 only ◐ blocked updates are out of scope, so an unknown requirement is flagged beside the button rather than held back from it. The confirmation dialog quotes the same number. Revealing incompatible updates never increases what the button will install.

**The protection isn't only in the card.** Both of this integration's install services refuse too, so an automation or a Developer Tools call hits the same wall:

- `custom_component_monitor.update_and_action` raises an error naming both versions and installs nothing.
- `custom_component_monitor.update_all` skips those components (naming them in the log) and installs the rest, rather than installing some and failing partway.

Two limits worth knowing:

- **Home Assistant's own `update.install`** — the update entity's more-info dialog, or an automation calling that service directly — is not this integration's service and cannot be intercepted. The card simply never offers it for a held-back update.
- **An unknown requirement is not a clearance.** Most components declare no minimum at all, so "Requirement unknown" is common and honest. It means nobody can tell you in advance, not that the update is fine.

Two counters are recorded on `sensor.hacs_updates` (`updates_blocked` and `updates_unknown_requirement`) so an automation can act on this without reading the whole list.

#### AI summaries & categories

The Update Action Tracker can optionally run each pending update through AI to produce a one-line summary and one or more category tags.

**Enable it** in **Settings → Devices & services → Custom Component Monitor → Configure**:

1. Turn on **Summarise & categorise updates with AI**.
2. Choose an **AI entity** — either an [AI Task](https://www.home-assistant.io/integrations/ai_task/) entity (Home Assistant 2025.7+) **or** a Conversation agent. If one doesn't work for your model, try the other.

Once enabled, a **Generate summaries (N)** button appears on the card whenever any visible update is still missing a summary. It calls [`custom_component_monitor.generate_summaries`](#custom_component_monitorgenerate_summaries) for exactly those updates and fills them in one by one as the model responds.

Notes:

- Categories are drawn from a fixed set: Bug fixes, New features, Documentation, Translations, Breaking changes, Dependencies, Other (an update can have several).
- Generation runs **in the background**, never during startup, so a slow model can't hold up Home Assistant. Each result is saved as it arrives, so a restart part-way through keeps whatever was already generated.
- Results are **cached per repository + target version**, and **only updates without a summary are ever sent to the AI**. A cached summary is never regenerated unless you ask for it with `force`.
- It degrades gracefully: if the AI backend can't return a usable result, the scan still completes and those updates simply show no summary (a warning in the log explains why). Failures are recorded and retried with a growing backoff — 15 minutes, 1 hour, 6 hours, then daily, stopping after 5 attempts. The **Generate summaries** button and `force: true` always retry regardless.
- Compatibility depends on the AI backend. In testing, an AI Task entity worked well with capable models (e.g. qwen) and cloud providers; some self-hosted models work better via a **Conversation agent**. The official OpenAI, Ollama, Anthropic, and Google Generative AI providers are good choices.

### Recently installed but unused card

Surfaces HACS integrations, themes, and frontend cards that were installed within a recent window (default 30 days) and are still unused — the "I installed this and forgot to wire it up" view. It reads the same `sensor.unused_*` entities as the main card and filters each unused list by how long ago the item was installed, so it needs no extra configuration to work.

#### Via UI

1. Edit a dashboard → **Add Card**
2. Search for **Recently installed but unused**
3. Optionally adjust the window (days) and visible sections

![The Recently installed but unused card editor](docs/images/card-editor-recently-installed.png)

#### Via YAML

```yaml
type: custom:recently-installed-unused-card
days_window: 30
```

#### Card Configuration

Every option below is available in the visual editor — no YAML required.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `title` | string | `Recently installed but unused` | Card title. Leave it blank in the editor to follow the default |
| `days_window` | number | `30` | Only show unused items installed within this many days (1–365) |
| `sections` | list | `["integrations", "themes", "frontend"]` | Which categories to display |

#### Card Features

- Lists only unused items installed within the configured window, newest installs first ("today", "1d ago", …)
- Groups results by Integrations / Themes / Frontend Cards, hiding empty groups
- Shows a count badge, or a friendly "all clear" message when nothing recent is unused
- Repository links and version per item
- Marks estimated install dates with a `~` (see the note below)
- **Visual config editor** for all options

#### How install dates work

HACS doesn't record when you installed anything, and a HACS *update* rewrites the component's
files — so before v1.13.0, install age came from the files on disk and an update reset the clock,
making a component you'd had for years look freshly installed.

From v1.13.0 the integration keeps its own record: the first time it sees a component installed,
that date is written down and **never moves forward again**. An update no longer resets it.

- Anything installed from v1.13.0 onwards gets an **exact** date.
- Anything you already had is **estimated** from the files on disk and shown with a `~`
  (`~14d ago`). Those estimates are the old, imperfect behaviour — they're now labelled rather
  than presented as fact, and they age out of the window on their own.
- Items whose install date can't be determined at all are hidden and counted in the footer.
- Ages measure whole elapsed days, not local clock time. From v1.17.3, the fallback
  used without a saved date registry also handles daylight-saving changes correctly.

The footer shows when exact tracking began, and `sensor.hacs_installed_components` carries the
same value as the `install_dates_since` attribute.

### New in HACS card

HACS adds new integrations, cards, themes and templates to its store in bulk. This card surfaces the genuinely new ones: it hides items flagged for another country (with an always-available audit list to review them), groups the remainder by what they do, and lets you dismiss entire categories in one tap.

#### Via UI

1. Edit a dashboard → **Add Card**
2. Search for **New in HACS**
3. Optionally adjust the entity, title, filter, and sorting

![The New in HACS card editor](docs/images/card-editor-new-items.png)

#### Via YAML

```yaml
type: custom:hacs-new-items-card
title: New in HACS
```

#### Card Configuration

Every option below is available in the visual editor — no YAML required.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `entity` | string | `sensor.hacs_new_items` | The sensor entity to read |
| `title` | string | `New in HACS` | Card title. Leave it blank in the editor to follow the default |
| `kind_filter` | string | `all` | Which kinds of item to show initially: `all`, `integration`, `card`, `theme`, or `template` |
| `sort` | string | `name` | Order of items within each group: `name` (A–Z, numbers by value), `newest`, `stars`, or `downloads`. Before v1.24.0 the default was `newest` |
| `show_hidden` | boolean | `false` | Start with the hidden (country-filtered) items expanded |
| `max_items_per_group` | number | `0` | Maximum items per category group (0 = all) |

#### Card Features

- Lists not-yet-installed repositories flagged new by HACS
- Hides items built for another country (with an audit list showing the match)
- Groups items alphabetically by what they do, with "Other" pinned last — 20 groups, from
  "Automation & scheduling" to "Weather & environment" (v1.17.0 added five of them)
- **Every group starts folded**, with **Expand all** / **Collapse all** beside the filter
  chips (v1.17.0+)
- Filter chips for All / Integrations / Cards / Themes / Templates (v1.17.4+)
- Items inside each group are listed **A–Z by name** (v1.24.0+); "Card 2" comes before
  "Card 10". Pick **Newest first**, **Most stars** or **Most downloads** in the card's
  **Sort items by** setting instead if you prefer
- Themes appear under **Dashboard & theming**; templates use the existing groups based on their subject
- **Dismiss all (n)** button per group — it asks for confirmation first — or tick individual
  items and **Dismiss N selected**
- Shows each item's display name, not its repository slug — the same name the HACS panel
  shows, with `owner/repo` on the tooltip (see
  [Where the names come from](#where-the-names-come-from))
- **The name is a link to the repository on GitHub**, opened in a new tab
- **Install button** per item — opens that repository's own HACS download screen, where the
  version picker, the README and the restart prompt all live
- Shows stars, downloads, age and a two-line description per item
- Single-item dismiss button on every row
- **Show hidden (n)** reveals country-hidden items with the matched term and field, plus a **Restore** button

#### Keeping HACS’s New list in step (v1.17.2)

Dismissing an item here also clears its **New** status in HACS. Items automatically
hidden for another country are cleared there too. This changes only review status:
nothing is installed, removed, or hidden from HACS search.

After upgrading, the next scan catches up items you already dismissed or country-hidden.
You do not need to review them again. Items still waiting for your review stay untouched.
From v1.17.4, integrations, cards, themes and templates all use this same review flow.
Installed items and unsupported HACS categories remain outside it, so counts can still differ.

**Restore** explicitly brings an eligible item back to both lists, even when it was first
seen more than 30 days ago. Country-hidden items remain in **Show hidden**, with their
reason and Restore available after syncing and restarting. Original first-seen dates
never reset. A restored item is not automatically hidden again.

If HACS is still starting, disabled, or cannot save, your decision is saved here and syncing
retries on the next scan. The sensor’s `hacs_sync_pending` and `hacs_sync_last_error`
attributes show work waiting and the last problem. Switching off new-item review stops
syncing; switching off country filtering stops new automatic country clears. Neither
switch silently marks previously reviewed HACS items New again—use Restore for that.

#### Where the names come from

HACS only stores a real display name for repositories it has fetched the contents of — in
practice, the ones you have installed. For everything else in the store it has nothing: the
2,244 new, not-installed repositories in one real store carried no name at all. The HACS
panel still shows readable names for them because it generates one from the repository name
at display time.

The card does the same thing, in the same order HACS does:

1. the `name` from the repository's `hacs.json`, if it has one — "Mushroom";
2. the integration's own `manifest.json` name — "Frigate";
3. otherwise the repository name tidied up.

Step 3 goes slightly further than HACS's version, which lower-cases anything it did not
capitalise itself: `ha-checklist-card` becomes **Checklist Card** rather than "Ha Checklist
Card", `ScentAirHABridge` becomes **Scent Air HA Bridge** rather than "Scentairhabridge",
and `pv_management` becomes **PV Management**. The `owner/repo` the item actually lives at
is still there on the row's tooltip, and the name itself links to the repository on GitHub.

#### Sensor: `sensor.hacs_new_items`

The sensor state is the number of visible (not hidden, not dismissed) new items. Its attributes include:

- `items` — list of visible new repositories (each with `name`, `full_name`, `kind`, `description`, `stars`, `downloads`, `age_days`, `category`, and `ai_pending`)
- `by_category` — count of items in each category group
- `hidden` — list of country-hidden items, each with `name`, `reason` (the matched term, field and country)
- `hidden_count` — number of hidden items
- `items_truncated` — how many visible items were held back because the list is longer than the attribute can carry (0 when nothing was held back)
- `hidden_truncated` — the same, for the hidden list
- `dismissed_count` — number of dismissed items
- `total_new` — total of visible + hidden + dismissed items
- `home_country` — the country code or name being checked
- `ai_enabled` — whether AI categorisation is switched on
- `ai_pending` — how many visible items are still missing a category
- `ai_in_progress` — true while a categorisation batch is running
- `ai_last_error` — the last AI failure message, or null when the last run was clean
- `ai_last_run` — timestamp of the last categorisation run
- `ai_rate_per_minute` — measured sorting throughput, in items per minute, or `null` before the first successful wave
- `ai_eta_seconds` — estimated seconds until `ai_pending` reaches zero at the measured rate, or `null` when there is nothing pending or no measurement yet

#### How fast the sorting runs

Sorting paces itself against your AI, not against a fixed item count (v1.15.1+). Each pass
sends a small wave of items, times it, and then decides what to do next:

- it remembers how many items per second it achieved **at each wave size** it has tried;
- a size it has never tried gets one wave to prove itself, up to 8 items at once;
- it then settles on whichever size measured best — bigger if bigger was faster, smaller if your
  AI handles one-at-a-time better than batches;
- any failure in a wave **halves** it immediately, so a struggling backend is backed off rather
  than hammered — and once things are working again the size climbs back by itself;
- after a stretch with no change it re-tries the sizes either side, because a measurement taken
  while the GPU was busy shouldn't hold forever.

A pass stops when it has spent its **AI sorting time per pass** budget (default 20 seconds,
settable 5–300 in the options), waits five seconds, and then starts the next pass — repeating
until nothing is left to sort. The first wave of a pass always runs to completion even if it
overruns the budget, so a model slower than the whole budget still makes progress every pass
instead of stalling forever.

The practical effect: the backlog clears as fast as your hardware allows. A local 9B model
answering in ~0.45 s per item clears a 177-item backlog in about two minutes. A slow cloud
model simply takes more passes, at the same five-second spacing, with no configuration change
and no manual service call.

**When the groups change, everything re-sorts itself.** A release that changes the group list
or the question the AI is asked (v1.17.0 did both) throws away the stored answers, so every
item is sorted again automatically after the restart — no service call, nothing to press. It
is the same background sorting as above, so it takes a couple of minutes on a local model and
the card stays usable while it runs. Items you have dismissed stay dismissed, and anything you
restored by hand stays visible.

#### Services

**`custom_component_monitor.dismiss_new_items`** — Hide reviewed items from this card and clear their **New** status in HACS. Give **exactly one** of `repositories`, `category` or `all`.

| Parameter | Required | Type | Description |
|-----------|----------|------|-------------|
| `repositories` | One of | list | Full names (e.g. `["owner/repo", ...]`) to dismiss. Anything not currently shown as new is ignored |
| `category` | One of | string | Dismiss every currently-shown new item in this category group (e.g. "Climate & heating") |
| `all` | One of | boolean | Dismiss every currently-shown new item |

**`custom_component_monitor.restore_new_items`** — Bring back items previously dismissed or auto-hidden **in both this card and HACS’s New listing**, unless already installed or no longer available. An item restored from auto-hide is also marked "never hide again", so the country rule can't hide it a second time. Give **exactly one** of `repositories`, `category` or `all`.

| Parameter | Required | Type | Description |
|-----------|----------|------|-------------|
| `repositories` | One of | list | Full names to restore. One that isn't currently dismissed or hidden is ignored |
| `category` | One of | string | Restore every hidden or dismissed item in this category group |
| `all` | One of | boolean | Restore every hidden and dismissed item |

**`custom_component_monitor.categorise_new_items`** — Manually categorise items. You should not normally need this: sorting starts by itself after every scan and keeps going until the backlog is clear (see [How fast the sorting runs](#how-fast-the-sorting-runs)). Requires AI summaries to be enabled in the integration options. Runs in the background; watch the sensor's `ai_pending`, `ai_rate_per_minute` and `ai_eta_seconds` attributes for progress.

| Parameter | Required | Type | Description |
|-----------|----------|------|-------------|
| `max_items` | No | number | Sort at most this many items (1–2000) and then stop for good — no background catch-up afterwards. Omit to sort the whole backlog |
| `max_seconds` | No | number | How long this one pass may spend on AI calls (1–600) before handing the rest to the background catch-up. Omit to use the **AI sorting time per pass** option |
| `force` | No | boolean | Re-categorise items that already have a cached category. Costs one AI call per item (default `false`) |

#### Country filtering

New items with a country or region name in their name, description, or GitHub topics are hidden if they don't match your home country. The match understands:

- **Full names and demonyms**: `Australia`, `Australian`, `Swedish`, `Dutch` (case-insensitive)
- **Short codes**: `AU`, `AUS`, `US`, `UK`, `NZ`, `Aus`, `Aust`, `Oz` (case-sensitive; only standalone tokens)
- **State codes**: `NSW`, `VIC`, `QLD`, `WA`, `SA`, `TAS`, `NT`, `ACT` (case-sensitive)

Short codes and state codes are matched case-sensitively as whole tokens, so `US` matches the country but not the substring inside "status" or "bus", and `DE` matches Germany but not "Delivery". Collision-prone two-letter and three-letter codes (`IT`, `IN`, `NO`, `SO`, `TO`, `ME`, `BE`, `IS`, `ID`, `AT`, `DE`, `TR`, `SG`, `ES`, `ESP`, `PL`, `FI` and others) are only reached via their full names or demonyms, never as bare codes — running the matcher over a real HACS store of 2,261 repositories showed each one hiding something unrelated: `TR` from "FRITZ!Box ... TR-064" and "GenieACS TR-069", `SG` from "Siedle SG-150", `ES` from the "Renpho ES-CS20M" scale, `ESP` from every ESP32/ESP8266 board, `PL` from "Fantasy PL" (the football league) and "Pool Lab PL Max Series", `FI` from "Poolex Silverline FI pool heat pumps". Each of those countries is still reached by its full name or demonym, so none of them is lost — only its most collision-prone short form. Related to that: a short code followed by a hyphen or underscore and then anything with a digit in it is read as a model number or a protocol, not a country, so "TR-064" and "SG-150" never match while "UK-based" and "US-only" still do — the digit is what makes the distinction safe.

Only the repository half of an `owner/repo` full name is scanned for a country — an author's GitHub handle says who wrote the thing, not who it's for, and handles carry nationality constantly (a generic e-ink bridge from `Jef-NL/trmnl-webhook-push`, a generic trading integration from `Smart-Home-Assistant-UK/homeassistant-trading212`). A country named in the repository name itself, like `energy_hub_poland`, still matches.

A demonym — "German", "Slovak", "Spanish" and the like — is also the name of a language, and a repository that simply lists the languages its interface has been translated into reads exactly like one built for that country. A word-clock card listing "German, Swiss German (Bärndütsch) and English", a quiz game with "English, German and Spanish" questions, and a SolaX energy card offering "English & Slovak" were all being hidden on that basis before this rule: when a demonym appears within 40 characters of the word "English" with no full stop in between, it's read as a translation credit, not a market, and discarded — because this house runs Home Assistant in English, so naming another language *alongside* English is what a translated UI does. This is deliberately narrow: it only ever discards a demonym (never a country's own name, never a bare code, never a brand), it never reaches across a full stop ("Norwegian electricity prices. Docs in English." still hides), and it doesn't apply to GitHub topics at all, since a bare one-word topic like `polish` carries no surrounding sentence to judge — that residue is what the audit list is for. Measured on a real 2,261-repository store, this rule took hides from 178 to 175 without losing a single correct one.

**Any home-country match beats every foreign match**, so a repository marked "AU/NZ energy prices" is kept even if it also mentions Sweden somewhere. Every hide is listed in the audit view with the matched term and field, so you can review them and **Restore** an item if the heuristic was wrong — restored items are never auto-hidden again.

#### Disabling the feature

New in HACS can be disabled in **Settings → Devices & services → Custom Component Monitor → Configure** by unchecking **Enable new item review**. When disabled, `sensor.hacs_new_items` is not created.

#### Recorder exclusion and the attribute cap

A real HACS store can flag thousands of repositories as new, and every one of them was once being written into this sensor's attributes. On a store with 2,240 new repositories that was 1.2 MB — and Home Assistant re-sends the full attribute payload to every connected dashboard on every refresh, not just to the recorder. The sensor now publishes at most 300 visible items and 100 hidden items, newest first (ties broken by stars); on that same store the attributes dropped to 221 KB. The counts are never capped — the sensor's state, `total_new`, `hidden_count` and `dismissed_count` always describe the whole queue — and when rows are held back, `items_truncated` and `hidden_truncated` say how many, so the card's header can honestly say "showing 300 of 2,069 to review" instead of quietly dropping the rest.

The two big lists are also excluded from Home Assistant's recorder in code, so they never reach the database regardless of your configuration. The snippet below is belt-and-braces on top of that — it keeps the database lean even if that changes — while the cap above is what protects the websocket, which the recorder exclusion alone does nothing for:

```yaml
recorder:
  exclude:
    entities:
      - sensor.hacs_new_items
      - sensor.hacs_installed_components
```

## Services

### `custom_component_monitor.scan_now`

Triggers an immediate scan of all HACS-installed custom components.

### `custom_component_monitor.update_and_action`

Installs a HACS update and creates a to-do item to track follow-up actions.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `entity_id` | Yes | The update entity to install, for example `update.my_integration_update` |
| `version` | No | Specific version to install. If omitted, installs the latest version |

From v1.19.0 it **refuses** an update whose component declares a minimum Home Assistant version newer than the one you are running, raising an error that names both versions and installing nothing — see [Home Assistant compatibility](#home-assistant-compatibility-v1190).

The to-do item created includes:

- **Summary**: `{Integration name} updated to {version} ({date})`
- **Description**: Update date, release URL, entity reference, and full release notes when available

Example service call:

```yaml
service: custom_component_monitor.update_and_action
data:
  entity_id: update.my_integration_update
```

### `custom_component_monitor.update_all`

Installs **every** pending HACS update in one call. It walks all `update` entities that are HACS-installed, on, and not already updating, and installs each one.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `create_actions` | No | When `true`, each update is installed via `update_and_action` so a follow-up to-do item is created per component (default `false`) |
| `entity_ids` | No | Only update these update entities. If omitted, every pending HACS update is installed. The card always passes an explicit list here — the rows it is showing, minus anything it is holding back |

From v1.19.0 any component that declares a minimum Home Assistant version newer than the one you are running is **skipped and named in the log**, so one incompatible component can't stop the rest from installing. That applies to entities you listed explicitly too — see [Home Assistant compatibility](#home-assistant-compatibility-v1190).

Example service call:

```yaml
service: custom_component_monitor.update_all
data:
  create_actions: true
```

### `custom_component_monitor.generate_summaries`

Generates the missing [AI summaries and categories](#ai-summaries--categories) for pending HACS updates. **Only updates that don't already have a summary are sent to the AI**, unless `force` is set — so calling it repeatedly is safe and costs nothing once every update is summarised.

Requires AI summaries to be enabled in the integration options; calling it otherwise raises an error rather than doing nothing silently.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `entity_ids` | No | Only summarise these `update.*` entities. If omitted, every pending update missing a summary is processed. The card's **Generate summaries** button passes the currently-shown set here |
| `force` | No | Regenerate even when a summary already exists, and ignore the retry backoff after previous failures. Costs one AI call per update (default `false`) |
| `max_items` | No | Stop after this many AI calls. Omit for no limit |

The service returns a response with the counts, so an automation can act on the outcome:

```yaml
action: custom_component_monitor.generate_summaries
response_variable: result
# result -> {"generated": 3, "failed": 0, "skipped": 12, "remaining": 0}
```

Example service call:

```yaml
service: custom_component_monitor.generate_summaries
data:
  max_items: 5
```

## Migration from HACS Update Action Tracker

Update Action Tracker functionality is now built into Custom Component Monitor under the `custom_component_monitor` domain.

If you previously used the separate Update Action Tracker integration:

1. Install or update **Custom Component Monitor** to v1.3.0 or later
2. Add the **Custom Component Monitor** integration if it is not already configured
3. Replace old card YAML with:

   ```yaml
   type: custom:update-action-tracker-card
   title: HACS Update Tracker
   ```

4. Replace service calls from `update_action_tracker.update_and_action` to `custom_component_monitor.update_and_action`
5. Confirm the to-do entity is `todo.hacs_update_actions`
6. Remove the old `update_action_tracker` custom integration once you have migrated dashboard cards and automations

## How Detection Works

### Integrations

Compares HACS-installed integration domains against `core.config_entries`. If a domain has no config entry, it's marked unused.

### Themes

Scans all Lovelace dashboard configurations and the system/user theme settings for theme name references. Includes fuzzy matching to handle naming variations (e.g. `ha-transformers-theme` → `transformers-themes`).

### Frontend Cards

Derives expected `custom:` card type names from HACS plugin JS filenames, then searches all Lovelace dashboards for matching `type: custom:xxx` references. Utility plugins like `card-mod` are special-cased.

### HACS Updates

`sensor.hacs_updates` counts HACS-installed components that have a pending update. A component is treated as having an update when its installed release version differs from the latest available version — or, for components that track a branch instead of releases, when the installed commit differs from the latest commit. The `updates` attribute lists each pending update with its current and available version, so a card or automation can react whenever the count rises above zero.

That comes from HACS's stored repository data, which is a snapshot written periodically and can lag reality in both directions — missing an update HACS has already surfaced, or still listing one you installed hours ago. The scan therefore **reconciles it against the live HACS `update.*` entities**, which are authoritative: an update only the entities know about is added (and can now get an AI summary), and a row the entity says is already installed or skipped is dropped. The card and the sensor consequently always describe the same set of updates.

The update card looks for pending `update.*` entities provided by HACS. For **Update & Action**, it calls Home Assistant's `update.install` service and then creates a persistent item in `todo.hacs_update_actions` with release context and release notes when available.

From v1.19.0 each reconciled row also carries `ha_requirement`, compared against the running Home Assistant version. Only version strings that can actually be ordered are trusted — a declared `">=2026.11.0"` or `"latest"` is reported as unknown rather than guessed at — and where two snapshot rows end up claiming the same update entity, the stricter of their two requirements is the one reported.

v1.19.0 read that requirement from HACS's stored `hacs.json` snapshot — which HACS keeps exactly one copy of per repository, refreshed from whatever version was being downloaded at the time. A newly-offered release does not get its own snapshot; it inherits whatever `homeassistant` value the *previously installed* release left behind. From v1.21.0 the requirement is instead re-read from the **offered** version's own `hacs.json`, fetched from that tag directly — see [Home Assistant compatibility](#home-assistant-compatibility-v1190) for what changed and why.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Development Approach

<img width="256" height="256" alt="Vibe Coding with GitHub Copilot 256x256" src="https://github.com/user-attachments/assets/bb41d075-6b3e-4f2b-a88e-94b2022b5d4f" />

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

If you encounter any issues, please report them on the [GitHub Issues page](https://github.com/loryanstrant/HA-CustomComponentMonitor/issues).
