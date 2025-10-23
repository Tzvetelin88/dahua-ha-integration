"""Camera platform for Dahua Stream integration."""
import logging
from typing import Optional

from homeassistant.components.camera import (
    Camera,
    CameraEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CAMERA, CAMERA_ICON, DOMAIN, NAME, VERSION
from . import DahuaStreamDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up camera platform."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DahuaStreamCamera(coordinator, entry)])


class DahuaStreamCamera(Camera):
    """Dahua Stream camera class."""

    def __init__(
        self,
        coordinator: DahuaStreamDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the camera."""
        super().__init__()
        self.coordinator = coordinator
        self.entry = entry
        self._attr_unique_id = f"{entry.entry_id}_camera"
        self._attr_icon = CAMERA_ICON
        self._attr_name = coordinator.get_name()
        self._attr_is_streaming = True
        self._attr_is_recording = False
        self._attr_motion_detection_enabled = False
        self._attr_supported_features = CameraEntityFeature.STREAM

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information about this camera."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.coordinator.get_name(),
            model="Dahua Camera",
            manufacturer="Dahua",
            sw_version=VERSION,
        )

    async def async_camera_image(
        self, width: Optional[int] = None, height: Optional[int] = None
    ) -> Optional[bytes]:
        """Return a still image response from the camera."""
        try:
            return await self.coordinator.client.async_get_snapshot(
                self.coordinator.get_channel()
            )
        except Exception as e:
            _LOGGER.error("Error getting camera image: %s", e)
            return None

    async def async_stream_source(self) -> Optional[str]:
        """Return the source of the stream."""
        return self.coordinator.get_rtsp_url()