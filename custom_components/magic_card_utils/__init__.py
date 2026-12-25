import json
import time
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig

from .const import DOMAIN, PANEL_ICON, PANEL_URL, STATIC_URL, panel_title
from .animations import async_setup_animations
from .images import async_setup_images
from .card_suggestions import async_register_card_suggestions
from .library import async_setup_library
from .library_contract import PROVIDER_URL
from .settings import ws_get_settings
from .themes import async_setup_themes
from .websocket import async_register_websocket


def _load_manifest_version() -> str:
    try:
        manifest_path = Path(__file__).parent / "manifest.json"
        return json.loads(manifest_path.read_text()).get("version", "0")
    except Exception:
        return "0"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up from a config entry."""
    await async_register_websocket(hass, entry)
    await async_setup_animations(hass)
    await async_setup_library(hass)
    async_register_card_suggestions(hass)
    await async_setup_images(hass)
    await async_setup_themes(hass)

    if not hass.data.get(f"{DOMAIN}_static_path_registered", False):
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    f"/{STATIC_URL}",
                    str(Path(__file__).parent / "www"),
                    False,
                )
            ]
        )
        hass.data[f"{DOMAIN}_static_path_registered"] = True

    if not hass.data.get(f"{DOMAIN}_provider_registered", False):
        # Loads on every Home Assistant page; the version query busts the browser cache.
        version = await hass.async_add_executor_job(_load_manifest_version)
        add_extra_js_url(hass, f"{PROVIDER_URL}?v={version}")
        hass.data[f"{DOMAIN}_provider_registered"] = True

    flag = f"{DOMAIN}_settings_ws_registered"
    if not hass.data.get(flag, False):
        websocket_api.async_register_command(hass, ws_get_settings)
        hass.data[flag] = True

    if entry.data.get("show_side_panel", True):
        await async_register_panel(hass)

    return True


async def async_register_panel(hass: HomeAssistant) -> None:
    """Register the sidebar panel."""
    version = await hass.async_add_executor_job(_load_manifest_version)

    panel_url = f"/{STATIC_URL}/magic_card_utils_panel.js?v={version}&t={int(time.time())}"

    await panel_custom.async_register_panel(
        hass,
        webcomponent_name="magic-card-utils-panel",
        frontend_url_path=PANEL_URL,
        sidebar_title=panel_title(hass.config.language),
        sidebar_icon=PANEL_ICON,
        module_url=panel_url,
        embed_iframe=False,
        require_admin=True,
    )


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Unregister the panel
    if entry.data.get("show_side_panel", True):
        frontend.async_remove_panel(hass, PANEL_URL)

    # Pop data
    hass.data.pop(DOMAIN, None)

    return True
