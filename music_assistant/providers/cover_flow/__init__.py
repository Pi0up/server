"""Cover Flow Plugin Provider for Music Assistant."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from mashumaro import DataClassDictMixin
from music_assistant_models.auth import Scope
from music_assistant_models.config_entries import (
    ConfigEntry,
    ConfigValueOption,
    ProviderConfig,
)
from music_assistant_models.enums import ConfigEntryType, ProviderFeature

from music_assistant.models.plugin import PluginProvider

if TYPE_CHECKING:
    from music_assistant_models.provider import ProviderManifest

    from music_assistant.mass import MusicAssistant
    from music_assistant.models import ProviderInstanceType

# Configuration keys
CONF_SHOW_DISC = "show_disc"
CONF_DISC_MODE = "disc_mode"
CONF_DISC_SPIN_STYLE = "disc_spin_style"
CONF_USE_DISCART = "use_discart"
CONF_STANDBY_ENABLED = "standby_enabled"
CONF_STANDBY_DELAY_SECONDS = "standby_delay_seconds"
CONF_AMBIENT_GLOW_ENABLED = "ambient_glow_enabled"
CONF_REFLECTION_INTENSITY = "reflection_intensity"

SUPPORTED_FEATURES: set[ProviderFeature] = set()


@dataclass
class CoverFlowConfig(DataClassDictMixin):
    """Server-level default configuration returned by the ``cover_flow/config`` API command."""

    show_disc: bool = True
    disc_mode: str = "auto"
    disc_spin_style: str = "realistic"
    use_discart: bool = True
    standby_enabled: bool = True
    standby_delay_seconds: int = 15
    ambient_glow_enabled: bool = True
    reflection_intensity: int = 20


async def setup(
    mass: MusicAssistant, manifest: ProviderManifest, config: ProviderConfig
) -> ProviderInstanceType:
    """Initialize provider(instance) with given configuration."""
    return CoverFlowPlugin(mass, manifest, config, SUPPORTED_FEATURES)


class CoverFlowPlugin(PluginProvider):
    """Cover Flow plugin provider for Music Assistant."""

    def __init__(
        self,
        mass: MusicAssistant,
        manifest: ProviderManifest,
        config: ProviderConfig,
        supported_features: set[ProviderFeature],
    ) -> None:
        """Initialize the Cover Flow plugin provider."""
        super().__init__(mass, manifest, config, supported_features)
        self._unregister_handles: list[Callable[[], None]] = []

    async def get_config_entries(self) -> tuple[ConfigEntry, ...]:
        """Return config entries for server-wide Cover Flow defaults."""
        return (
            ConfigEntry(
                key=CONF_SHOW_DISC,
                type=ConfigEntryType.BOOLEAN,
                default_value=True,
            ),
            ConfigEntry(
                key=CONF_DISC_MODE,
                type=ConfigEntryType.STRING,
                default_value="auto",
                depends_on=CONF_SHOW_DISC,
                options=[
                    ConfigValueOption("auto"),
                    ConfigValueOption("vinyl"),
                    ConfigValueOption("cd"),
                    ConfigValueOption("off"),
                ],
            ),
            ConfigEntry(
                key=CONF_DISC_SPIN_STYLE,
                type=ConfigEntryType.STRING,
                default_value="realistic",
                depends_on=CONF_SHOW_DISC,
                options=[
                    ConfigValueOption("calm"),
                    ConfigValueOption("realistic"),
                ],
            ),
            ConfigEntry(
                key=CONF_USE_DISCART,
                type=ConfigEntryType.BOOLEAN,
                default_value=True,
                depends_on=CONF_SHOW_DISC,
            ),
            ConfigEntry(
                key=CONF_STANDBY_ENABLED,
                type=ConfigEntryType.BOOLEAN,
                default_value=True,
            ),
            ConfigEntry(
                key=CONF_STANDBY_DELAY_SECONDS,
                type=ConfigEntryType.INTEGER,
                default_value=15,
                range=(5, 120),
                depends_on=CONF_STANDBY_ENABLED,
            ),
            ConfigEntry(
                key=CONF_AMBIENT_GLOW_ENABLED,
                type=ConfigEntryType.BOOLEAN,
                default_value=True,
            ),
            ConfigEntry(
                key=CONF_REFLECTION_INTENSITY,
                type=ConfigEntryType.INTEGER,
                default_value=20,
                range=(0, 100),
            ),
        )

    async def loaded_in_mass(self) -> None:
        """Register the Cover Flow configuration command once loaded."""
        await super().loaded_in_mass()
        self._unregister_handles.append(
            self.mass.register_api_command(
                "cover_flow/config",
                self.get_cover_flow_config,
                required_scope=Scope.PROVIDERS_READ,
            )
        )

    async def unload(self, is_removed: bool = False) -> None:
        """Unregister API commands when the plugin is unloaded."""
        self.logger.debug("Cover Flow unload called, is_removed=%s", is_removed)
        for unregister in self._unregister_handles:
            unregister()
        self._unregister_handles.clear()

    async def get_cover_flow_config(self) -> CoverFlowConfig:
        """Return server-level default settings for the Cover Flow frontend view."""
        return CoverFlowConfig(
            show_disc=cast("bool", self.config.get_value(CONF_SHOW_DISC, True)),
            disc_mode=cast("str", self.config.get_value(CONF_DISC_MODE, "auto")),
            disc_spin_style=cast("str", self.config.get_value(CONF_DISC_SPIN_STYLE, "realistic")),
            use_discart=cast("bool", self.config.get_value(CONF_USE_DISCART, True)),
            standby_enabled=cast("bool", self.config.get_value(CONF_STANDBY_ENABLED, True)),
            standby_delay_seconds=cast(
                "int", self.config.get_value(CONF_STANDBY_DELAY_SECONDS, 15)
            ),
            ambient_glow_enabled=cast(
                "bool", self.config.get_value(CONF_AMBIENT_GLOW_ENABLED, True)
            ),
            reflection_intensity=cast(
                "int", self.config.get_value(CONF_REFLECTION_INTENSITY, 20)
            ),
        )
