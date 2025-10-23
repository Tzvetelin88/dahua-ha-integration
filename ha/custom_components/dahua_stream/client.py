"""Dahua Camera Client.

This module provides a client for communicating with Dahua cameras.
"""
import logging
import ssl
import asyncio
from typing import Optional

import aiohttp
from aiohttp.client_exceptions import ClientError

from .digest import DigestAuth

_LOGGER = logging.getLogger(__name__)

# Timeout for API requests in seconds
TIMEOUT_SECONDS = 10

# Create a SSL context that doesn't verify certificates
SSL_CONTEXT = ssl.create_default_context()
SSL_CONTEXT.set_ciphers("DEFAULT")
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


class DahuaClient:
    """Client for communicating with Dahua cameras.
    
    This client handles authentication, getting snapshots, and getting RTSP URLs.
    """

    def __init__(
        self, 
        username: str, 
        password: str, 
        address: str, 
        port: int, 
        rtsp_port: int, 
        session: aiohttp.ClientSession
    ) -> None:
        """Initialize the client.
        
        Args:
            username: The username for authentication
            password: The password for authentication
            address: The camera's IP address or hostname
            port: The camera's HTTP port
            rtsp_port: The camera's RTSP port
            session: The aiohttp client session
        """
        self._username = username
        self._password = password
        self._address = address
        self._port = port
        self._rtsp_port = rtsp_port
        self._session = session
        
        protocol = "https" if int(port) == 443 else "http"
        self._base = f"{protocol}://{address}:{port}"

    def get_rtsp_stream_url(self, channel: int = 1, subtype: int = 0) -> str:
        """Get the RTSP stream URL.
        
        Args:
            channel: The camera channel (default: 1)
            subtype: The stream type (0=Main stream, 1=Sub stream) (default: 0)
            
        Returns:
            The RTSP stream URL
        """
        return f"rtsp://{self._username}:{self._password}@{self._address}:{self._rtsp_port}/cam/realmonitor?channel={channel}&subtype={subtype}"

    async def async_get_snapshot(self, channel_number: int = 1) -> bytes:
        """Get a snapshot from the camera.
        
        Args:
            channel_number: The camera channel number (default: 1)
            
        Returns:
            The snapshot image data as bytes
        """
        url = f"/cgi-bin/snapshot.cgi?channel={channel_number}"
        return await self.get_bytes(url)

    async def async_get_machine_name(self) -> dict:
        """Get the camera's machine name.
        
        Returns:
            A dictionary containing the camera's machine name
        """
        try:
            response = None
            try:
                auth = DigestAuth(self._username, self._password, self._session)
                response = await auth.request("GET", f"{self._base}/cgi-bin/magicBox.cgi?action=getMachineName")
                response.raise_for_status()
                data = await response.text()
                
                # Parse the response
                return await self._parse_dahua_api_response(data)
            finally:
                if response is not None:
                    response.close()
        except Exception as e:
            _LOGGER.error("Error getting machine name: %s", e)
            return {"name": "Unknown"}

    async def async_test_connection(self) -> bool:
        """Test the connection to the camera.
        
        Returns:
            True if the connection is successful, False otherwise
        """
        try:
            machine_name = await self.async_get_machine_name()
            return "name" in machine_name
        except Exception as e:
            _LOGGER.error("Error testing connection: %s", e)
            return False

    async def get_bytes(self, url: str) -> bytes:
        """Get binary data from the API.
        
        Args:
            url: The URL to request
            
        Returns:
            The binary response data
        """
        async with asyncio.timeout(TIMEOUT_SECONDS):
            response = None
            try:
                auth = DigestAuth(self._username, self._password, self._session)
                response = await auth.request("GET", self._base + url)
                response.raise_for_status()

                return await response.read()
            finally:
                if response is not None:
                    response.close()

    async def get(self, url: str) -> dict:
        """Get data from the API.
        
        Args:
            url: The URL to request
            
        Returns:
            The parsed response data as a dictionary
        """
        async with asyncio.timeout(TIMEOUT_SECONDS):
            response = None
            try:
                auth = DigestAuth(self._username, self._password, self._session)
                response = await auth.request("GET", self._base + url)
                response.raise_for_status()
                data = await response.text()
                
                return await self._parse_dahua_api_response(data)
            finally:
                if response is not None:
                    response.close()

    @staticmethod
    async def _parse_dahua_api_response(data: str) -> dict:
        """Parse a Dahua API response.
        
        Dahua APIs return text in the format:
        key1=value1
        key2=value2
        
        This method converts that to a dictionary.
        
        Args:
            data: The API response text
            
        Returns:
            A dictionary of key-value pairs
        """
        lines = data.splitlines()
        data_dict = {}
        for line in lines:
            parts = line.split("=", 1)
            if len(parts) == 2:
                data_dict[parts[0]] = parts[1]
            else:
                # We didn't get a key=value. We just got a key.
                data_dict[parts[0]] = line
        return data_dict