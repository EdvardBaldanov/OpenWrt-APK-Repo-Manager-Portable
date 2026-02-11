# Alpine Repo Manager (Portable)

A standalone, portable manager for Alpine Linux `.apk` repositories. This tool allows you to host, index, and sign APK repositories with ease.

## Features

- **Web Dashboard**: Manage your repository and tracks through a clean web interface.
- **Automatic Indexing**: Generates `APKINDEX.adb` (APK v3) from your packages.
- **Secure Signing**: Supports Ed25519 PEM keys for repository signing.
- **Portability**: Designed to run as a single binary or a standalone Python project.
- **API Support**: Includes endpoints for discovery, tracking, and manual updates.

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Dashboard**:
   ```bash
   python3 dashboard.py
   ```

3. **Configure Keys**:
   The manager will automatically generate a new Ed25519 key pair (`secret.pem` and `public.pem`) in the root directory if they don't exist.

4. **Add Packages**:
   Place your `.apk` files into the `www/` directory.

5. **Update Index**:
   Use the dashboard's "Update" button or run `python3 apk_manager.py` manually.

## Directory Structure

- `dashboard.py`: Main web server and management logic.
- `apk_manager.py`: Core logic for indexing and signing.
- `apk_utils.py`: Low-level wrappers for `apk` binaries.
- `paths.py`: Global path configurations.
- `www/`: This is where your repository files are served from.

## License

MIT License