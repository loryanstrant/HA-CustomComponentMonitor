"""The country check must not hold up Home Assistant (GH#81).

It used to run every pattern over every new repository, on the event loop,
every hour: about 24 seconds of freeze on a store with 6,155 new items.
"""
from __future__ import annotations

import threading
from unittest.mock import AsyncMock, patch

import pytest

from homeassistant.core import HomeAssistant

from custom_components.custom_component_monitor import countries, sensor
from custom_components.custom_component_monitor.new_items import NewItemRegistry
from custom_components.custom_component_monitor.sensor import ComponentScanner


def repo(full_name: str, description: str | None, topics: list | None = None) -> dict:
    return {
        "full_name": full_name,
        "category": "integration",
        "installed": False,
        "new": True,
        "manifest_name": full_name.split("/")[-1],
        "description": description,
        "topics": topics,
    }


@pytest.fixture
def repos() -> dict[str, dict]:
    return {
        "1": repo("a/swedish-post", "PostNord deliveries in Sweden", ["sweden"]),
        "2": repo("a/au-nz-energy", "AU/NZ electricity prices", ["energy"]),
        "3": repo("a/plain", "Does something useful", None),
        "4": repo("a/no-text", None, ["", None, "sv-SE"]),
    }


@pytest.fixture
def calls():
    """Record each country check: the repository, and the thread it ran on."""
    seen: list[tuple[str, int]] = []
    real = countries.classify

    def _spy(fields, **kwargs):
        seen.append((fields["full_name"], threading.get_ident()))
        return real(fields, **kwargs)

    with patch.object(sensor, "classify", _spy):
        yield seen


@pytest.fixture
def scan(hass: HomeAssistant, repos):
    scanner = ComponentScanner(hass)
    registry = NewItemRegistry(hass)

    async def _scan(**kwargs):
        with patch.object(
            ComponentScanner, "_load_hacs_repositories", AsyncMock(return_value=repos)
        ):
            return await scanner.scan_new_items(registry, **kwargs)

    _scan.registry = registry
    _scan.scanner = scanner
    return _scan


async def test_runs_away_from_the_event_loop(scan, calls):
    result = await scan()

    assert len(calls) == 4
    assert threading.get_ident() not in {thread for _name, thread in calls}
    assert {i["full_name"] for i in result["hidden"]} == {"a/swedish-post", "a/no-text"}
    assert {i["full_name"] for i in result["items"]} == {"a/au-nz-energy", "a/plain"}


async def test_second_scan_checks_nothing_and_answers_the_same(scan, calls):
    first = await scan()
    calls.clear()
    second = await scan()

    assert calls == []
    assert second["hidden"] == first["hidden"]
    assert second["items"] == first["items"]


@pytest.mark.parametrize(
    "change",
    [
        {"description": "Bus times in Norway"},
        {"topics": ["norway"]},
        {"manifest_name": "Norway buses"},
    ],
)
async def test_changed_text_is_checked_again(scan, calls, repos, change):
    await scan()
    calls.clear()
    repos["3"].update(change)
    result = await scan()

    assert [name for name, _thread in calls] == ["a/plain"]
    assert "a/plain" in {i["full_name"] for i in result["hidden"]}


@pytest.mark.parametrize(
    "settings", [{"home_country": "SE"}, {"extra_home_terms": ["postnord"]}]
)
async def test_changed_country_settings_check_everything_again(scan, calls, settings):
    await scan()
    calls.clear()
    result = await scan(**settings)

    assert len(calls) == 4
    assert "a/swedish-post" in {i["full_name"] for i in result["items"]}


async def test_departed_repositories_are_forgotten(scan, repos):
    await scan()
    del repos["1"]
    await scan()

    assert len(scan.scanner._country_verdicts) == 3


async def test_items_that_need_no_verdict_are_not_checked(scan, calls):
    await scan()
    calls.clear()
    scan.scanner._country_verdicts = {}
    scan.registry.dismiss("a/swedish-post")
    await scan()
    assert "a/swedish-post" not in {name for name, _thread in calls}

    calls.clear()
    scan.scanner._country_verdicts = {}
    result = await scan(auto_hide_foreign=False)
    assert calls == []
    assert result["hidden"] == []


# -- skipping words that cannot match changes no verdict ----------------------


def _scan_every_pattern(text, field_name, terms):
    """``countries._scan`` as it was in 1.24.0, before the shortcut."""
    lowered = text.lower()
    found = []
    for term in terms:
        match = term.pattern.search(lowered if term.kind == "long" else text)
        if match:
            if term.is_demonym and countries._is_language_list(
                lowered, match.start(), match.end()
            ):
                continue
            found.append(
                countries.CountryMatch(
                    term.country, text[match.start() : match.end()], field_name
                )
            )
    return found


def _corpus() -> list[dict]:
    extras = countries._terms_for("AU", ("Bunnings", "wa"))
    # From the tables as well as the terms, so a term whose shortcut text did
    # not belong to its pattern would show up as a different verdict.
    words = {term.literal for term in extras} | set(countries._BRANDS)
    for info in countries._COUNTRIES:
        words |= {info.alpha2, info.alpha3, info.name}
        words |= {*info.alt_names, *info.demonyms, *info.extra_codes}
    words = sorted(words)
    shapes = (
        "{}", "x{}", "{}x", "for {} users", "{}-064", "{}-based", "{}_card",
        "English and {}", "{}. Docs in English.", "Ä{}", "{}ü",
    )
    texts = [
        shape.format(variant)
        for word in words
        for variant in {word, word.lower(), word.upper(), word.title()}
        for shape in shapes
    ]
    return [
        {
            "name": text,
            "full_name": f"owner/{text}",
            "description": f"{text} and {texts[-index]}",
            "topics": [text],
        }
        for index, text in enumerate(texts)
    ]


@pytest.mark.parametrize("home", ["AU", "DE", "TR"])
def test_verdicts_match_the_unoptimised_check(home):
    corpus = _corpus()[:: 1 if home == "AU" else 7]
    kwargs = {"home_country": home, "extra_home_terms": ["Bunnings", "wa"]}
    fast = [countries.classify(fields, **kwargs) for fields in corpus]
    with patch.object(countries, "_scan", _scan_every_pattern):
        slow = [countries.classify(fields, **kwargs) for fields in corpus]

    assert fast == slow
    assert any(v.hide for v in fast) and any(not v.hide for v in fast)
