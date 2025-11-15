# Screenshot Capture Tool

A Python tool that captures full-page screenshots by intelligently scrolling through web pages.

## Features

- **Smart Scrolling**: Uses overlapping screenshots to ensure no content is missed
- **Batch Processing**: Capture multiple URLs in one command
- **Organized Output**: Screenshots saved in timestamped folders by domain
- **Customizable**: Adjust window size, overlap percentage, and output directory
- **Headless Mode**: Runs in background by default (can show browser with `--show-browser`)

## Installation

### Prerequisites
- Python 3.11.2 or higher
- Google Chrome or Chromium browser
- ChromeDriver

### Install ChromeDriver

**macOS:**
```bash
brew install chromedriver
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install chromium-chromedriver
```

**Windows:**
Download from https://chromedriver.chromium.org/

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Capture a single URL:
```bash
python screenshot_capture.py https://example.com
```

Capture multiple URLs:
```bash
python screenshot_capture.py https://example.com https://google.com https://github.com
```

### Advanced Options

```bash
# Specify output directory
python screenshot_capture.py https://example.com --output my_screenshots

# Custom window size
python screenshot_capture.py https://example.com --width 1440 --height 900

# Show browser window (useful for debugging)
python screenshot_capture.py https://example.com --show-browser

# Adjust overlap between screenshots (0.1 = 10% overlap)
python screenshot_capture.py https://example.com --overlap 0.2
```

## Output Structure

Screenshots are saved in the following structure:
```
screenshots/
├── example.com_20240101_120000/
│   ├── screenshot_001.png
│   ├── screenshot_002.png
│   ├── screenshot_003.png
│   └── capture_info.txt
└── google.com_20240101_120100/
    ├── screenshot_001.png
    └── capture_info.txt
```

## How It Works

1. **Smart Scrolling**: The tool calculates the optimal scroll distance based on viewport height
2. **Overlap**: By default, uses 15% overlap between screenshots to ensure no content is missed
3. **Efficient Capture**: Minimizes the number of screenshots while capturing everything
4. **Info File**: Each capture includes metadata about the process (URL, dimensions, timestamp, etc.)

## Example

```bash
# Capture a landing page with custom settings
python screenshot_capture.py https://www.apple.com \
    --width 1920 \
    --height 1080 \
    --overlap 0.2 \
    --output apple_screenshots
```

## Troubleshooting

1. **ChromeDriver not found**: Ensure ChromeDriver is installed and in your PATH
2. **Chrome version mismatch**: Update ChromeDriver to match your Chrome version
3. **Permission errors**: Run with appropriate permissions or use `--no-sandbox` option (already included)