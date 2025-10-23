"""Constants for the Dahua Stream integration."""

# Base component constants
NAME = "Dahua Stream"
DOMAIN = "dahua_stream"
DOMAIN_DATA = f"{DOMAIN}_data"
VERSION = "0.1.0"

# Icons
ICON = "mdi:camera"
CAMERA_ICON = "mdi:camera"

# Platforms
CAMERA = "camera"
PLATFORMS = [CAMERA]

# Configuration and options
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_ADDRESS = "address"
CONF_PORT = "port"
CONF_RTSP_PORT = "rtsp_port"
CONF_CHANNEL = "channel"
CONF_FPS = "fps"

# Defaults
DEFAULT_NAME = "Dahua Camera"
DEFAULT_PORT = 80
DEFAULT_RTSP_PORT = 554
DEFAULT_CHANNEL = 1
DEFAULT_FPS = 5

STARTUP_MESSAGE = f"""
-------------------------------------------------------------------
{NAME}
Version: {VERSION}
This is a custom integration for Dahua camera streaming!
-------------------------------------------------------------------
"""