# Dahua Camera Sample Script

This sample script demonstrates how to authenticate with a Dahua camera and capture an image using the Dahua API. It's a standalone script that doesn't require Home Assistant to run.

## Prerequisites

Before running the script, make sure you have the following:

1. Python 3.7 or higher installed
2. The following Python packages installed:
   - aiohttp
   - yarl

You can install these packages using pip:

```bash
pip install aiohttp yarl
```

## Usage

The script accepts the following command-line arguments:

- `--username`: Camera username (required)
- `--password`: Camera password (required)
- `--address`: Camera IP address or hostname (required)
- `--port`: Camera HTTP port (default: 80)
- `--channel`: Camera channel number (default: 1)
- `--output`: Output file name (default: snapshot.jpg)

### Example

```bash
python3 sample.py --username admin --password your_password --address 192.168.1.100 --port 443 --channel 2 --web-port 9000 --fps 25
```

This will:
1. Connect to the camera at 192.168.1.100 using the provided credentials
2. Get the camera name
3. Stream in realtime using MJPEG http://localhost:9000 or RTSP with VLC or custom HA integration

### Advanced Example

```bash
python3 sample.py --username admin --password your_password --address 192.168.1.100 --port 443 --channel 2 --output camera2.jpg
```

This will:
1. Connect to the camera at 192.168.1.100 on port 443 (HTTPS) using the provided credentials
2. Get the camera name
3. Take a snapshot from channel 2
4. Save the snapshot to camera2.jpg in the current directory

## Notes

- For standalone cameras, the channel number is typically 1.
- For NVRs (Network Video Recorders), the channel number corresponds to the camera number (1 for the first camera, 2 for the second camera, etc.).
- The script automatically handles HTTP and HTTPS connections based on the port number (port 443 uses HTTPS).
- The script uses digest authentication, which is required by Dahua cameras.
- The script disables SSL certificate verification, which is necessary for self-signed certificates commonly used by cameras.

## Troubleshooting

If you encounter issues:

1. Make sure the camera is reachable from your network
2. Verify that the username and password are correct
3. Check if the camera supports the snapshot API (most Dahua cameras do)
4. For NVRs, make sure you're using the correct channel number
5. If using HTTPS (port 443), make sure the camera has HTTPS enabled

## How It Works

The script:

1. Sets up an aiohttp session with SSL context
2. Creates a DigestAuth object for authentication
3. Makes a request to the camera's snapshot endpoint
4. Saves the binary image data to a file

The authentication process uses digest authentication, which is required by Dahua cameras. The script includes a custom implementation of digest authentication for aiohttp.

## Integration with Home Assistant

This script demonstrates the core functionality used by the Dahua integration for Home Assistant. If you want to integrate your Dahua camera with Home Assistant, you can use the Dahua integration available through HACS (Home Assistant Community Store).