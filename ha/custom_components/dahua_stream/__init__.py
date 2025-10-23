"""The Dahua Stream integration."""
import asyncio
import logging
import ssl
from datetime import timedelta
from typing import Any

from aiohttp import ClientSession, TCPConnector
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import DahuaClient, SSL_CONTEXT
from .const import (
    CAMERA,
    CONF_ADDRESS,
    CONF_CHANNEL,
    CONF_FPS,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_RTSP_PORT,
    CONF_USERNAME,
    DEFAULT_FPS,
    DOMAIN,
    PLATFORMS,
    STARTUP_MESSAGE,
)

_LOGGER = logging.getLogger(__name__)

# Time between updating data from the camera
SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up this integration using UI."""
    if hass.data.get(DOMAIN) is None:
        hass.data.setdefault(DOMAIN, {})
        _LOGGER.info(STARTUP_MESSAGE)

    username = entry.data.get(CONF_USERNAME)
    password = entry.data.get(CONF_PASSWORD)
    address = entry.data.get(CONF_ADDRESS)
    port = int(entry.data.get(CONF_PORT))
    rtsp_port = int(entry.data.get(CONF_RTSP_PORT))
    channel = int(entry.data.get(CONF_CHANNEL, 1))
    fps = int(entry.data.get(CONF_FPS, DEFAULT_FPS))

    coordinator = DahuaStreamDataUpdateCoordinator(
        hass=hass,
        address=address,
        port=port,
        rtsp_port=rtsp_port,
        username=username,
        password=password,
        channel=channel,
        fps=fps,
    )
    await coordinator.async_config_entry_first_refresh()

    if not coordinator.last_update_success:
        raise ConfigEntryNotReady

    hass.data[DOMAIN][entry.entry_id] = coordinator

    # Track which platforms to load
    platforms_to_load = []
    for platform in PLATFORMS:
        if entry.options.get(platform, True):
            coordinator.platforms.append(platform)
            platforms_to_load.append(platform)
            
    # Load all platforms at once
    if platforms_to_load:
        hass.async_create_task(
            hass.config_entries.async_forward_entry_setups(entry, platforms_to_load)
        )

    entry.add_update_listener(async_reload_entry)
    return True


class DahuaStreamDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the camera."""

    def __init__(
        self,
        hass: HomeAssistant,
        address: str,
        port: int,
        rtsp_port: int,
        username: str,
        password: str,
        channel: int,
        fps: int,
    ) -> None:
        """Initialize."""
        # Create a TCP connector with SSL context
        connector = TCPConnector(enable_cleanup_closed=True, ssl=SSL_CONTEXT)
        self._session = ClientSession(connector=connector)

        # Create the client
        self.client = DahuaClient(
            username=username,
            password=password,
            address=address,
            port=port,
            rtsp_port=rtsp_port,
            session=self._session,
        )

        self.platforms = []
        self._channel = channel
        self._fps = fps
        self._name = None

        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=SCAN_INTERVAL)

    async def _async_update_data(self):
        """Update data via library."""
        try:
            # Get the camera name if we don't have it yet
            if self._name is None:
                machine_name = await self.client.async_get_machine_name()
                self._name = machine_name.get("name", "Dahua Camera")

            # Return data for the coordinator
            return {
                "name": self._name,
                "channel": self._channel,
                "fps": self._fps,
            }
        except Exception as exception:
            raise UpdateFailed(exception) from exception

    async def async_close_session(self) -> None:
        """Close the aiohttp session."""
        if self._session:
            await self._session.close()
            self._session = None

    def get_rtsp_url(self, subtype: int = 0) -> str:
        """Get the RTSP URL for the camera."""
        return self.client.get_rtsp_stream_url(self._channel, subtype)

    def get_channel(self) -> int:
        """Get the camera channel."""
        return self._channel

    def get_fps(self) -> int:
        """Get the camera FPS."""
        return self._fps

    def get_name(self) -> str:
        """Get the camera name."""
        return self._name


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Handle removal of an entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    
    # Get the list of platforms to unload
    platforms_to_unload = [platform for platform in PLATFORMS if platform in coordinator.platforms]
    
    # Unload all platforms at once
    if platforms_to_unload:
        unloaded = await hass.config_entries.async_unload_platforms(entry, platforms_to_unload)
    else:
        unloaded = True
    if unloaded:
        await coordinator.async_close_session()
        hass.data[DOMAIN].pop(entry.entry_id)

    return unloaded


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)