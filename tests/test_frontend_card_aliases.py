"""A card published as ``<x>-card`` is recognised when used as ``custom:<x>``.

Plotly Graph Card ships ``plotly-graph-card.js`` from the repository
``lovelace-plotly-graph-card`` and registers its element through a variable,
so the JS scan never sees its real name; dashboards use it as
``custom:plotly-graph``. Every name the scanner derived ended in ``-card``,
and the card was reported unused on dashboards that used it.
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from homeassistant.core import HomeAssistant

from custom_components.custom_component_monitor.install_dates import (
    InstallDateRegistry,
)
from custom_components.custom_component_monitor.sensor import ComponentScanner

# The registration as the Plotly Graph Card source writes it.
PLOTLY_JS = (
    'const componentName = isProduction ? "plotly-graph" : "plotly-graph-dev";\n'
    "customElements.define(componentName, PlotlyGraph);\n"
)


def plugin(full_name: str, filename: str) -> dict:
    return {
        "full_name": full_name,
        "category": "plugin",
        "installed": True,
        "manifest_name": full_name.split("/")[-1],
        "version_installed": "v1.0.0",
        "repository_manifest": {"filename": filename},
    }


async def scan(
    hass: HomeAssistant,
    registry: InstallDateRegistry,
    tmp_path: Path,
    repo: dict,
    js: str,
    used_types: set[str],
) -> dict:
    """Run scan_frontend over one plugin whose JS sits in a temp community dir."""
    repo_dir = tmp_path / "www" / "community" / repo["full_name"].split("/")[-1]
    repo_dir.mkdir(parents=True)
    (repo_dir / repo["repository_manifest"]["filename"]).write_text(js)

    scanner = ComponentScanner(hass, registry)
    scanner.config_dir = tmp_path
    with (
        patch.object(
            ComponentScanner,
            "_load_hacs_repositories",
            AsyncMock(return_value={"1": repo}),
        ),
        patch.object(
            ComponentScanner,
            "_collect_used_card_types",
            AsyncMock(return_value=used_types),
        ),
        patch.object(
            ComponentScanner,
            "_collect_used_icon_prefixes",
            AsyncMock(return_value=set()),
        ),
        patch.object(
            ComponentScanner,
            "_resolve_install_path_and_timestamp",
            return_value=(None, None),
        ),
    ):
        return await scanner.scan_frontend()


PLOTLY = plugin("dbuezas/lovelace-plotly-graph-card", "plotly-graph-card.js")


async def test_plotly_graph_card_used_as_custom_plotly_graph_is_used(
    hass: HomeAssistant, registry: InstallDateRegistry, tmp_path: Path
):
    result = await scan(hass, registry, tmp_path, PLOTLY, PLOTLY_JS, {"plotly-graph"})

    assert [e["name"] for e in result["used"]] == ["lovelace-plotly-graph-card"]
    assert result["unused"] == []


async def test_plotly_graph_card_on_no_dashboard_is_still_unused(
    hass: HomeAssistant, registry: InstallDateRegistry, tmp_path: Path
):
    result = await scan(hass, registry, tmp_path, PLOTLY, PLOTLY_JS, set())

    assert result["used"] == []
    assert [e["name"] for e in result["unused"]] == ["lovelace-plotly-graph-card"]


async def test_the_alias_is_not_used_as_a_prefix(
    hass: HomeAssistant, registry: InstallDateRegistry, tmp_path: Path
):
    """``foo-bar-card`` may answer to ``foo-bar``, but not to ``foo-bar-baz``."""
    repo = plugin("someone/foo-bar-card", "foo-bar-card.js")
    js = "customElements.define(name, FooBar);\n"

    result = await scan(hass, registry, tmp_path, repo, js, {"foo-bar-baz"})

    assert result["used"] == []
    assert [e["name"] for e in result["unused"]] == ["foo-bar-card"]


@pytest.mark.parametrize(
    ("card_types", "aliases"),
    [
        (["plotly-graph-card", "lovelace-plotly-graph-card"],
         ["plotly-graph", "lovelace-plotly-graph"]),
        # A custom element name must contain a hyphen, so "button" is no alias.
        (["button-card"], []),
        # Already derived: not repeated.
        (["plotly-graph-card", "plotly-graph"], []),
        (["mushroom"], []),
    ],
)
def test_exact_card_type_aliases(card_types: list[str], aliases: list[str]):
    assert ComponentScanner._exact_card_type_aliases(card_types) == aliases
