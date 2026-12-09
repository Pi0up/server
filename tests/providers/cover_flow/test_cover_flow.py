"""Tests for the Cover Flow plugin provider."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from music_assistant_models.auth import Scope

from music_assistant.providers.cover_flow import (
    CONF_AMBIENT_GLOW_ENABLED,
    CONF_DISC_MODE,
    CONF_DISC_SPIN_STYLE,
    CONF_REFLECTION_INTENSITY,
    CONF_SHOW_DISC,
    CONF_STANDBY_DELAY_SECONDS,
    CONF_STANDBY_ENABLED,
    CONF_USE_DISCART,
    CoverFlowConfig,
    CoverFlowPlugin,
    setup,
)


def _make_mock_config(values: dict[str, object] | None = None) -> MagicMock:
    """Create a mock ProviderConfig returning default or overridden values."""
    store = values or {}
    config = MagicMock()
    config.instance_id = "cover_flow"
    config.name = "Cover Flow"
    config.enabled = True
    config.get_value.side_effect = lambda key, default=None: store.get(key, default)
    return config


def _make_mock_manifest() -> MagicMock:
    """Create a mock ProviderManifest for Cover Flow."""
    manifest = MagicMock()
    manifest.domain = "cover_flow"
    manifest.name = "Cover Flow"
    return manifest


@pytest.mark.asyncio
async def test_setup_registers_and_unregisters_config_command() -> None:
    """Verify setup, config entries, API command registration, and clean unload."""
    unregister = MagicMock()
    mass = MagicMock()
    mass.register_api_command.return_value = unregister

    config = _make_mock_config(
        {
            CONF_SHOW_DISC: False,
            CONF_DISC_MODE: "cd",
            CONF_DISC_SPIN_STYLE: "realistic",
            CONF_USE_DISCART: False,
            CONF_STANDBY_ENABLED: True,
            CONF_STANDBY_DELAY_SECONDS: 30,
            CONF_AMBIENT_GLOW_ENABLED: True,
            CONF_REFLECTION_INTENSITY: 65,
        }
    )

    provider = await setup(mass, _make_mock_manifest(), config)
    assert isinstance(provider, CoverFlowPlugin)

    entries = await provider.get_config_entries()
    keys = {entry.key for entry in entries}
    assert keys == {
        CONF_SHOW_DISC,
        CONF_DISC_MODE,
        CONF_DISC_SPIN_STYLE,
        CONF_USE_DISCART,
        CONF_STANDBY_ENABLED,
        CONF_STANDBY_DELAY_SECONDS,
        CONF_AMBIENT_GLOW_ENABLED,
        CONF_REFLECTION_INTENSITY,
    }

    await provider.loaded_in_mass()
    mass.register_api_command.assert_called_once_with(
        "cover_flow/config",
        provider.get_cover_flow_config,
        required_scope=Scope.PROVIDERS_READ,
    )

    result = await provider.get_cover_flow_config()
    assert result == CoverFlowConfig(
        show_disc=False,
        disc_mode="cd",
        disc_spin_style="realistic",
        use_discart=False,
        standby_enabled=True,
        standby_delay_seconds=30,
        ambient_glow_enabled=True,
        reflection_intensity=65,
    )

    await provider.unload(is_removed=True)
    unregister.assert_called_once()
