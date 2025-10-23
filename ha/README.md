# Dahua Stream Integration for Home Assistant

This custom integration allows you to stream video from Dahua cameras in Home Assistant. It supports both MJPEG streaming (directly in the browser) and RTSP streaming (via external players like VLC).

## Features

- **Camera Integration**: View your Dahua camera feeds directly in Home Assistant
- **Snapshot Support**: Take and view snapshots from your cameras
- **RTSP Streaming**: Stream high-quality video using RTSP
- **Multiple Channels**: Support for standalone cameras and NVRs with multiple channels
- **Easy Setup**: Simple configuration through the Home Assistant UI

## Installation

### HACS Installation (Recommended)

1. Make sure you have [HACS](https://hacs.xyz/) installed
2. Go to HACS > Integrations
3. Click the "+" button in the bottom right corner
4. Search for "Dahua Stream"
5. Click "Install"
6. Restart Home Assistant

### Manual Installation

1. Download the `dahua_stream` folder from this repository
2. Copy it to your Home Assistant `custom_components` directory
3. Restart Home Assistant

## Configuration

1. Go to Home Assistant > Settings > Devices & Services
2. Click "Add Integration" in the bottom right corner
3. Search for "Dahua Stream"
4. Fill in the required information:
   - **Username**: Your camera's username
   - **Password**: Your camera's password
   - **IP Address or Hostname**: Your camera's IP address or hostname
   - **HTTP Port**: Your camera's HTTP port (default: 80)
   - **RTSP Port**: Your camera's RTSP port (default: 554)
   - **Camera Channel**: Channel number (1 for standalone cameras, channel number for NVRs)
   - **Frames Per Second**: FPS for MJPEG streaming (default: 5)
5. Click "Submit"

## Usage

Once configured, your Dahua camera will appear as a camera entity in Home Assistant. You can:

- View the camera feed in the Home Assistant UI
- Add the camera to your dashboards
- Take snapshots
- Stream video to external players using the RTSP URL

## Troubleshooting

### Cannot Connect to Camera

- Make sure your camera is powered on and connected to the network
- Verify that the IP address, username, and password are correct
- Check if the HTTP port is accessible (not blocked by a firewall)
- Try accessing the camera's web interface directly to confirm it's working

### Poor Streaming Performance

- Reduce the FPS setting for MJPEG streaming
- Use RTSP streaming for better performance with external players
- Make sure your network has sufficient bandwidth

### Camera Not Showing in Home Assistant

- Restart Home Assistant
- Check the Home Assistant logs for errors
- Verify that the integration is properly installed and configured

## Requirements

- Home Assistant 2023.1.0 or newer (including the latest versions)
- Dahua camera or NVR with HTTP and RTSP access
- Network connectivity between Home Assistant and the camera

## Compatibility

This integration has been updated to work with the latest versions of Home Assistant. It uses the newer platform loading and unloading methods (`async_forward_entry_setups` and `async_unload_platforms`) which are required for compatibility with recent Home Assistant releases.

## Credits

This integration is based on the sample code from the Dahua camera streaming project.