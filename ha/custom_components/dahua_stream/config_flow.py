"""Config flow for Dahua Stream integration."""
import logging
import ssl
from typing import Any, Dict, Optional

import voluptuous as vol
from aiohttp import ClientSession, TCPConnector
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError

from .client import DahuaClient, SSL_CONTEXT
from .const import (
    CONF_ADDRESS,
    CONF_CHANNEL,
    CONF_FPS,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_RTSP_PORT,
    CONF_USERNAME,
    DEFAULT_CHANNEL,
    DEFAULT_FPS,
    DEFAULT_PORT,
    DEFAULT_RTSP_PORT,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

# Schema for the configuration flow
STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
        vol.Required(CONF_ADDRESS): str,
        vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
        vol.Required(CONF_RTSP_PORT, default=DEFAULT_RTSP_PORT): int,
        vol.Required(CONF_CHANNEL, default=DEFAULT_CHANNEL): int,
        vol.Required(CONF_FPS, default=DEFAULT_FPS): int,
    }
)


async def validate_input(hass: HomeAssistant, data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate the user input allows us to connect.

    Data has the keys from STEP_USER_DATA_SCHEMA with values provided by the user.
    """
    # Create a TCP connector with SSL context
    connector = TCPConnector(enable_cleanup_closed=True, ssl=SSL_CONTEXT)
    session = ClientSession(connector=connector)

    try:
        client = DahuaClient(
            username=data[CONF_USERNAME],
            password=data[CONF_PASSWORD],
            address=data[CONF_ADDRESS],
            port=data[CONF_PORT],
            rtsp_port=data[CONF_RTSP_PORT],
            session=session,
        )

        # Test the connection
        if not await client.async_test_connection():
            raise CannotConnect

        # Get the camera name
        machine_name = await client.async_get_machine_name()
        name = machine_name.get("name", "Dahua Camera")

        return {"title": name}
    except Exception as e:
        _LOGGER.error("Error connecting to camera: %s", e)
        raise CannotConnect
    finally:
        await session.close()


class DahuaStreamConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Dahua Stream."""

    VERSION = 1

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: Dict[str, str] = {}

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
                return self.async_create_entry(title=info["title"], data=user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""