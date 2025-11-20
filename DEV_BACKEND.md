# Dev notes: connecting Expo mobile app to your local Django backend

This file explains how the Expo app picks a backend address and how to run the server for device/emulator testing.

API helper: `mobile-app/src/services/api.js`
- The helper tries to detect your machine IP from the Expo manifest (`Constants.manifest.debuggerHost`).
- If it finds the host it will use that IP with port 8000.
- If running on Android it falls back to `10.0.2.2:8000` (Android emulator mapping).
- Otherwise it falls back to `http://localhost:8000`.

Running Django so a device can reach it:
1. Run the server bound to all interfaces:

```powershell
python manage.py runserver 0.0.0.0:8000
```

2. Find your machine LAN IP (e.g., `ipconfig` -> IPv4 Address) and use that IP in the Expo app QR mode (Expo should detect automatically).

Using ngrok:
1. `ngrok http 8000`
2. Copy HTTPS forwarding URL and set it in `mobile-app/src/services/api.js` if you want a quick override.

Firewall:
- Ensure Windows Firewall allows inbound traffic on port 8000 when testing with a physical device.

Production note:
- For production builds set a fixed API URL via environment variables or a runtime configuration. Do not rely on the manifest detection.
