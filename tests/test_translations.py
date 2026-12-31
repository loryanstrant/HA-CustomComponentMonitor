"""Every bundled language matches the English file, and changes no sensor ID."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.custom_component_monitor.const import DOMAIN

COMPONENT = Path(__file__).parents[1] / "custom_components" / DOMAIN
LANGUAGES = sorted(
    p.stem for p in (COMPONENT / "translations").glob("*.json") if p.stem != "en"
)


def flat(node: dict, prefix: str = "") -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in node.items():
        if isinstance(value, dict):
            out.update(flat(value, f"{prefix}{key}."))
        else:
            out[prefix + key] = value
    return out


def load(name: str) -> dict:
    return json.loads((COMPONENT / name).read_text(encoding="utf-8"))


def placeholders(text: str) -> list[str]:
    return sorted(re.findall(r"\{[^}]*\}", text))


def test_english_matches_strings():
    assert load("translations/en.json") == load("strings.json")


def test_german_and_dutch_are_bundled():
    assert {"de", "nl"} <= set(LANGUAGES)


@pytest.mark.parametrize("language", LANGUAGES)
def test_language_has_every_text(language: str):
    english = flat(load("translations/en.json"))
    translated = flat(load(f"translations/{language}.json"))

    assert translated.keys() == english.keys()
    for key, text in translated.items():
        assert text.strip(), key
        assert placeholders(text) == placeholders(english[key]), key


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("action", ["dismiss_new_items", "restore_new_items"])
def test_field_names_people_must_type_stay_in_english(language: str, action: str):
    text = load(f"translations/{language}.json")["services"][action]["description"]
    for field in ("repositories", "category", "all"):
        assert re.search(rf"\b{field}\b", text), field


@pytest.mark.parametrize("language", ["en", *LANGUAGES])
async def test_sensor_ids_do_not_follow_the_language(
    hass: HomeAssistant, language: str
):
    """The cards look these IDs up by name."""
    hass.config.language = language
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    ids = set(hass.states.async_entity_ids("sensor"))
    assert ids >= {
        "sensor.hacs_installed_components",
        "sensor.unused_custom_integrations",
        "sensor.unused_custom_themes",
        "sensor.unused_frontend_resources",
        "sensor.hacs_updates",
        "sensor.hacs_new_items",
    }


@pytest.mark.parametrize("language", ["en", *LANGUAGES])
async def test_units_are_translated_but_stored_in_english(
    hass: HomeAssistant, entity_registry: er.EntityRegistry, language: str
):
    """The stored unit must not follow the language, or statistics would break."""
    hass.config.language = language
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    texts = load(f"translations/{language}.json")["entity"]["sensor"]
    for entity_id, unit in {
        "sensor.hacs_installed_components": "components",
        "sensor.unused_custom_integrations": "integrations",
        "sensor.unused_custom_themes": "themes",
        "sensor.unused_frontend_resources": "resources",
        "sensor.hacs_updates": "updates",
        "sensor.hacs_new_items": "items",
    }.items():
        assert hass.states.get(entity_id).attributes["unit_of_measurement"] == unit
        key = entity_registry.async_get(entity_id).translation_key
        assert texts[key]["unit_of_measurement"], entity_id
