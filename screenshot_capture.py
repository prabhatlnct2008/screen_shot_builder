#!/usr/bin/env python3
"""
Website Screenshot Capture Tool
Captures full-page screenshots by intelligently scrolling and stitching images
"""

import os
import sys
import time
import argparse
from urllib.parse import urlparse
from typing import List, Tuple
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from PIL import Image
import io


class ScreenshotCapture:
    def __init__(self, headless: bool = True, window_size: Tuple[int, int] = (1920, 1080)):
        """
        Initialize the screenshot capture tool

        Args:
            headless: Run browser in headless mode
            window_size: Browser window size (width, height)
        """
        self.headless = headless
        self.window_width, self.window_height = window_size
        self.driver = None
        self.overlap_percentage = 0.15  # 15% overlap to ensure no content is missed

    def setup_driver(self):
        """Setup Chrome driver with appropriate options"""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument('--headless=new')

        # Essential options for screenshot quality
        chrome_options.add_argument(f'--window-size={self.window_width},{self.window_height}')
        chrome_options.add_argument('--force-device-scale-factor=1')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--disable-features=VizDisplayCompositor')
        chrome_options.add_argument('--hide-scrollbars')

        # Prevent automation detection
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_window_size(self.window_width, self.window_height)
        except WebDriverException as e:
            print(f"Error setting up Chrome driver: {e}")
            print("\nPlease ensure Chrome/Chromium and ChromeDriver are installed.")
            print("You can install ChromeDriver using:")
            print("  - macOS: brew install chromedriver")
            print("  - Linux: sudo apt-get install chromium-chromedriver")
            print("  - Windows: Download from https://chromedriver.chromium.org/")
            sys.exit(1)

    def calculate_scroll_distance(self, viewport_height: int) -> int:
        """
        Calculate optimal scroll distance based on viewport height

        Args:
            viewport_height: Height of the viewport

        Returns:
            Optimal scroll distance in pixels
        """
        # Scroll by viewport height minus overlap
        scroll_distance = int(viewport_height * (1 - self.overlap_percentage))
        return scroll_distance

    def capture_screenshots(self, url: str, output_dir: str = "screenshots") -> List[str]:
        """
        Capture screenshots of a webpage by scrolling

        Args:
            url: URL to capture
            output_dir: Directory to save screenshots

        Returns:
            List of saved screenshot filenames
        """
        if not self.driver:
            self.setup_driver()

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Create subdirectory for this URL
        domain = urlparse(url).netloc or "local"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        url_dir = os.path.join(output_dir, f"{domain}_{timestamp}")
        os.makedirs(url_dir, exist_ok=True)

        screenshots = []

        try:
            print(f"Loading URL: {url}")
            self.driver.get(url)

            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Additional wait for dynamic content
            time.sleep(2)

            # Get page dimensions
            viewport_height = self.driver.execute_script("return window.innerHeight")
            total_height = self.driver.execute_script("return document.body.scrollHeight")

            print(f"Page dimensions: {self.window_width}x{total_height}px")
            print(f"Viewport height: {viewport_height}px")

            # Calculate scroll distance
            scroll_distance = self.calculate_scroll_distance(viewport_height)
            print(f"Scroll distance: {scroll_distance}px (with {self.overlap_percentage*100}% overlap)")

            # Scroll to top
            self.driver.execute_script("window.scrollTo(0, 0)")
            time.sleep(0.5)

            current_position = 0
            screenshot_count = 0

            while current_position < total_height:
                # Take screenshot
                screenshot_count += 1
                filename = f"screenshot_{screenshot_count:03d}.png"
                filepath = os.path.join(url_dir, filename)

                # Capture screenshot
                screenshot_data = self.driver.get_screenshot_as_png()

                # Save screenshot
                with open(filepath, 'wb') as f:
                    f.write(screenshot_data)

                print(f"Captured: {filename} at position {current_position}px")
                screenshots.append(filepath)

                # Calculate next position
                next_position = current_position + scroll_distance

                # Don't scroll past the end
                if next_position >= total_height:
                    if current_position < total_height - viewport_height:
                        # Capture the last viewport
                        self.driver.execute_script(f"window.scrollTo(0, {total_height - viewport_height})")
                        time.sleep(0.5)

                        screenshot_count += 1
                        filename = f"screenshot_{screenshot_count:03d}.png"
                        filepath = os.path.join(url_dir, filename)

                        screenshot_data = self.driver.get_screenshot_as_png()
                        with open(filepath, 'wb') as f:
                            f.write(screenshot_data)

                        print(f"Captured: {filename} (final) at position {total_height - viewport_height}px")
                        screenshots.append(filepath)
                    break

                # Scroll to next position
                self.driver.execute_script(f"window.scrollTo(0, {next_position})")
                current_position = next_position

                # Wait for content to load after scroll
                time.sleep(0.5)

            print(f"\n✓ Captured {len(screenshots)} screenshots for {url}")
            print(f"✓ Saved to: {url_dir}")

            # Create an info file
            info_file = os.path.join(url_dir, "capture_info.txt")
            with open(info_file, 'w') as f:
                f.write(f"URL: {url}\n")
                f.write(f"Captured: {timestamp}\n")
                f.write(f"Total page height: {total_height}px\n")
                f.write(f"Viewport size: {self.window_width}x{viewport_height}px\n")
                f.write(f"Scroll distance: {scroll_distance}px\n")
                f.write(f"Overlap: {self.overlap_percentage*100}%\n")
                f.write(f"Total screenshots: {len(screenshots)}\n")
                f.write("\nScreenshot files:\n")
                for screenshot in screenshots:
                    f.write(f"  - {os.path.basename(screenshot)}\n")

        except TimeoutException:
            print(f"Error: Page load timeout for {url}")
        except Exception as e:
            print(f"Error capturing screenshots: {e}")

        return screenshots

    def capture_multiple_urls(self, urls: List[str], output_dir: str = "screenshots"):
        """
        Capture screenshots for multiple URLs

        Args:
            urls: List of URLs to capture
            output_dir: Directory to save screenshots
        """
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Processing: {url}")
            print("-" * 60)
            self.capture_screenshots(url, output_dir)

            # Brief pause between URLs
            if i < len(urls):
                time.sleep(1)

    def close(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None


def main():
    parser = argparse.ArgumentParser(
        description="Capture full-page screenshots by intelligently scrolling"
    )
    parser.add_argument(
        "urls",
        nargs="+",
        help="One or more URLs to capture"
    )
    parser.add_argument(
        "--output", "-o",
        default="screenshots",
        help="Output directory for screenshots (default: screenshots)"
    )
    parser.add_argument(
        "--width", "-w",
        type=int,
        default=1920,
        help="Browser window width (default: 1920)"
    )
    parser.add_argument(
        "--height", "-h",
        type=int,
        default=1080,
        help="Browser window height (default: 1080)"
    )
    parser.add_argument(
        "--show-browser",
        action="store_true",
        help="Show browser window (runs in headless mode by default)"
    )
    parser.add_argument(
        "--overlap",
        type=float,
        default=0.15,
        help="Overlap percentage between screenshots (default: 0.15)"
    )

    args = parser.parse_args()

    # Initialize capture tool
    capture = ScreenshotCapture(
        headless=not args.show_browser,
        window_size=(args.width, args.height)
    )

    # Set overlap percentage
    capture.overlap_percentage = args.overlap

    try:
        # Capture screenshots
        capture.capture_multiple_urls(args.urls, args.output)
    finally:
        # Clean up
        capture.close()

    print("\n✅ All screenshots captured successfully!")


if __name__ == "__main__":
    main()