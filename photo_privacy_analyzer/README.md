# Photo Privacy Analyzer

A desktop application (PyQt5) that inspects a photo's EXIF metadata, flags privacy
risks (GPS location, device info, software trace), and lets you strip metadata
before sharing the image.

## Features

- Drag & drop or browse to load a JPG / PNG / WEBP image
- Parses EXIF metadata: camera model, ISO, shutter speed, aperture, date taken, software
- Detects embedded GPS coordinates and offers a one-click "Open in Map" link
- Computes a 0–100 privacy risk score with a SAFE / MEDIUM / HIGH status
- Removes all metadata and saves a clean copy of the image
- Exports a privacy report as `.txt` or `.json`
- Copies the EXIF + score data to the clipboard as JSON
- English / Russian interface, switchable at runtime, remembered in `config.json`
- Remembers the last opened image and automatically reopens it on startup
- All errors are logged to `app.log` instead of failing silently

## Project Structure

```
photo_privacy_analyzer/
├── main.py                  # Application entry point
├── config.json              # Persisted settings (language, last opened image)
├── app.log                  # Created at runtime; logs warnings/errors
├── requirements.txt
├── core/                    # Business logic, no UI dependencies
│   ├── exif_reader.py       # EXIF / GPS extraction
│   ├── privacy_score.py     # Risk scoring algorithm
│   ├── metadata_cleaner.py  # Metadata stripping
│   └── report_builder.py    # Text / JSON report generation
├── ui/                      # PyQt5 widgets and main window
│   ├── styles.py            # Dark theme stylesheet
│   ├── drop_area.py         # Drag & drop image preview
│   ├── exif_panel.py        # EXIF metadata display
│   ├── score_panel.py       # Privacy score display
│   ├── actions_panel.py     # Remove / export / copy buttons
│   └── main_window.py       # Main window; restores last session, persists state
└── utils/                   # Shared helpers
    ├── config_manager.py    # config.json load/save, session persistence
    ├── i18n.py              # Translations and language switching
    └── logger.py            # Shared file logger used across the app
```

## Requirements

- Python 3.8+
- PyQt5
- Pillow

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

1. Drag an image onto the drop area, or click **Select Image**.
2. Review the extracted EXIF metadata and privacy score.
3. If GPS data is present, click **Open in Map** to see exactly where it points.
4. Use **Remove Metadata** to save a clean copy of the photo, **Export Report**
   to save a `.txt` or `.json` summary, or **Copy JSON** to copy the data to
   the clipboard.

## Configuration

`config.json` stores user preferences and session state: the selected
interface language and the path to the last opened image. It is created
automatically and updated whenever the language changes or a new image is
loaded.

```json
{
  "language": "en",
  "last_image_path": null
}
```

## Session Restore

On startup, the app checks `last_image_path` in `config.json`. If it points
to a file that still exists, that image is reloaded automatically along with
its EXIF data and privacy score. If the file was moved, deleted, or can no
longer be read, the app starts with an empty state instead — no error dialog
is shown for a restore failure, it's simply logged.

## Notes

- All EXIF/GPS data is processed locally; the application makes no network
  requests except opening the system browser for the optional "Open in Map"
  link.
- If Pillow is not installed, the app still runs but cannot read EXIF data or
  strip metadata.
- Errors and warnings (failed image loads, config/log read or write issues,
  failed exports, etc.) are written to `app.log` next to `main.py` so issues
  can be diagnosed without crashing the UI.
