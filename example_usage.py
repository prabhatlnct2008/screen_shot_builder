#!/usr/bin/env python3
"""
Example usage of the Screenshot Capture Tool
"""

from screenshot_capture import ScreenshotCapture


def main():
    # Example 1: Single URL with default settings
    print("Example 1: Capturing a single URL")
    print("-" * 40)

    capture = ScreenshotCapture(headless=True, window_size=(1920, 1080))

    try:
        # Capture Google's homepage
        screenshots = capture.capture_screenshots("https://www.google.com")
        print(f"Captured {len(screenshots)} screenshots")
    finally:
        capture.close()

    print("\n")

    # Example 2: Multiple URLs with custom settings
    print("Example 2: Capturing multiple URLs with custom settings")
    print("-" * 40)

    # Initialize with custom window size and visible browser
    capture = ScreenshotCapture(headless=False, window_size=(1440, 900))

    # Set custom overlap
    capture.overlap_percentage = 0.2  # 20% overlap

    urls = [
        "https://www.python.org",
        "https://github.com"
    ]

    try:
        capture.capture_multiple_urls(urls, output_dir="custom_screenshots")
    finally:
        capture.close()

    print("\n✅ Examples completed successfully!")


if __name__ == "__main__":
    main()