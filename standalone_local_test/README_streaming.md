# Dahua Camera Streaming Script

This script allows you to authenticate with a Dahua camera and stream video to a web browser. It provides a simple web interface for viewing the camera's stream in real-time without requiring any plugins or special software.

## Features

- **Real-time streaming**: View your Dahua camera's feed in any web browser
- **MJPEG streaming**: Compatible with all modern browsers
- **Snapshot capture**: Take and download snapshots from the camera
- **Camera information**: View basic camera information
- **RTSP URL display**: Shows the RTSP URL for use with media players like VLC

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
- `--web-port`: Web server port (default: 8080)
- `--fps`: Frames per second for streaming (default: 5)
- `--snapshot`: Take a snapshot and save it to a file instead of starting the streaming server
- `--output`: Output file name for snapshot (default: snapshot.jpg)

### Streaming Example

To start the streaming server:

```bash
python sample.py --username admin --password your_password --address 192.168.1.100 --web-port 8080 --fps 5
```

This will:
1. Connect to the camera at 192.168.1.100 using the provided credentials
2. Start a web server on port 8080
3. Stream the camera feed at 5 frames per second

Once the server is running, open your web browser and navigate to:
```
http://localhost:8080
```

You should see the camera stream in your browser. You can also:
- Download a snapshot by clicking the "Download Snapshot" button
- View the RTSP URL for use with media players like VLC

### Snapshot Example

If you just want to take a snapshot without starting the streaming server:

```bash
python sample.py --username admin --password your_password --address 192.168.1.100 --snapshot --output camera.jpg
```

This will:
1. Connect to the camera at 192.168.1.100 using the provided credentials
2. Take a snapshot
3. Save it to camera.jpg in the current directory

### Advanced Example

```bash
python sample.py --username admin --password your_password --address 192.168.1.100 --port 443 --channel 2 --web-port 9000 --fps 10
```

This will:
1. Connect to the camera at 192.168.1.100 on port 443 (HTTPS) using the provided credentials
2. Stream from channel 2 (useful for NVRs with multiple cameras)
3. Start a web server on port 9000
4. Stream the camera feed at 10 frames per second

## Notes

- For standalone cameras, the channel number is typically 1.
- For NVRs (Network Video Recorders), the channel number corresponds to the camera number (1 for the first camera, 2 for the second camera, etc.).
- Higher FPS values provide smoother video but increase network and CPU usage.
- The script automatically handles HTTP and HTTPS connections based on the port number (port 443 uses HTTPS).
- The script uses digest authentication, which is required by Dahua cameras.
- The script disables SSL certificate verification, which is necessary for self-signed certificates commonly used by cameras.

## Troubleshooting

If you encounter issues:

1. Make sure the camera is reachable from your network
2. Verify that the username and password are correct
3. Try reducing the FPS if the stream is unstable
4. For NVRs, make sure you're using the correct channel number
5. If using HTTPS (port 443), make sure the camera has HTTPS enabled
6. Check your firewall settings to ensure the web server port is accessible

## How It Works

The script:

1. Authenticates with the Dahua camera using digest authentication
2. Starts a web server that serves an HTML page with an embedded MJPEG stream
3. Creates the MJPEG stream by repeatedly fetching snapshots from the camera
3. Creates the MJPEG stream by repeatedly fetching snapshots from the camera
4. Serves the stream to the browser as a multipart HTTP response

This approach is compatible with all modern browsers and doesn't require any plugins or special software.

## Limitations

- The stream quality is limited by the snapshot quality provided by the camera
- Higher FPS values may cause performance issues on slower networks or computers
- The script doesn't support audio streaming
- The script doesn't support PTZ controls (pan, tilt, zoom)