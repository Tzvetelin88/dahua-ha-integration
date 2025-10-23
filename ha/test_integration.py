#!/usr/bin/env python3
"""
Test script for the Dahua Stream integration.

This script tests the basic functionality of the integration:
1. Connecting to a camera
2. Getting a snapshot
3. Getting the RTSP URL

Usage:
    python test_integration.py --username USERNAME --password PASSWORD --address ADDRESS [--port PORT] [--rtsp-port RTSP_PORT] [--channel CHANNEL]
"""
import argparse
import asyncio
import os
import ssl
import sys
from datetime import datetime

import aiohttp
from aiohttp import ClientSession, TCPConnector

# Add the custom_components directory to the path so we can import the integration
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from custom_components.dahua_stream.client import DahuaClient


# Create a SSL context that doesn't verify certificates
SSL_CONTEXT = ssl.create_default_context()
SSL_CONTEXT.set_ciphers("DEFAULT")
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


async def test_integration(args):
    """Test the integration."""
    print(f"Testing connection to {args.address}...")
    
    # Create a TCP connector with SSL context
    connector = TCPConnector(enable_cleanup_closed=True, ssl=SSL_CONTEXT)
    session = ClientSession(connector=connector)
    
    try:
        # Create the client
        client = DahuaClient(
            username=args.username,
            password=args.password,
            address=args.address,
            port=args.port,
            rtsp_port=args.rtsp_port,
            session=session,
        )
        
        # Test the connection
        print("Testing connection...")
        if await client.async_test_connection():
            print("✅ Connection successful!")
        else:
            print("❌ Connection failed!")
            return
        
        # Get the camera name
        print("Getting camera name...")
        machine_name = await client.async_get_machine_name()
        name = machine_name.get("name", "Unknown")
        print(f"✅ Camera name: {name}")
        
        # Get a snapshot
        print(f"Taking snapshot from channel {args.channel}...")
        try:
            snapshot = await client.async_get_snapshot(args.channel)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"snapshot_{timestamp}.jpg"
            with open(filename, "wb") as f:
                f.write(snapshot)
            print(f"✅ Snapshot saved to {filename}")
        except Exception as e:
            print(f"❌ Failed to get snapshot: {e}")
        
        # Get the RTSP URL
        print("Getting RTSP URL...")
        rtsp_url = client.get_rtsp_stream_url(args.channel)
        print(f"✅ RTSP URL: {rtsp_url}")
        print("To test the RTSP stream, open this URL in VLC or another media player.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await session.close()


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Test the Dahua Stream integration")
    parser.add_argument("--username", required=True, help="Camera username")
    parser.add_argument("--password", required=True, help="Camera password")
    parser.add_argument("--address", required=True, help="Camera IP address or hostname")
    parser.add_argument("--port", type=int, default=80, help="Camera HTTP port (default: 80)")
    parser.add_argument("--rtsp-port", type=int, default=554, help="Camera RTSP port (default: 554)")
    parser.add_argument("--channel", type=int, default=1, help="Camera channel (default: 1)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    asyncio.run(test_integration(args))