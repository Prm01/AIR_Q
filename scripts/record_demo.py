import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:8501"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "demo"
OUTPUT_DIR.mkdir(exist_ok=True)


def take_screenshot(page, name, full_page=True):
    path = OUTPUT_DIR / f"{name}.png"
    page.screenshot(path=str(path), full_page=full_page)
    print(f"  Screenshot: {path}")


def run_demo():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
        )
        page = context.new_page()

        print("1. Live Overview Page...")
        page.goto(BASE_URL, wait_until="networkidle")
        time.sleep(5)
        take_screenshot(page, "01_live_overview")

        print("2. AQI Forecast & Attribution...")
        page.click("text=AQI Forecast")
        time.sleep(5)
        take_screenshot(page, "02_forecast_attribution")

        print("3. Geospatial Maps...")
        page.click("text=Geospatial Maps")
        time.sleep(6)
        take_screenshot(page, "03_geospatial_maps")

        print("4. City Comparison...")
        page.click("text=City Comparison")
        time.sleep(5)
        take_screenshot(page, "04_city_comparison")

        print("5. Enforcement Intelligence...")
        page.click("text=Enforcement Intelligence")
        time.sleep(5)
        take_screenshot(page, "05_enforcement_intelligence")

        print("6. Health Advisory...")
        page.click("text=Health Advisory")
        time.sleep(4)
        take_screenshot(page, "06_health_advisory")

        print("7. Switching city to Mumbai...")
        page.select_option('select[aria-label="City"]', "Mumbai")
        time.sleep(6)
        take_screenshot(page, "07_mumbai_overview")

        print("8. Record video of page transitions...")
        video_path = OUTPUT_DIR / "demo_walkthrough.mp4"
        page_video = context.new_page()
        page_video.goto(BASE_URL, wait_until="networkidle")
        time.sleep(3)

        pages_to_visit = [
            "AQI Forecast",
            "Geospatial Maps",
            "City Comparison",
            "Enforcement Intelligence",
            "Health Advisory",
        ]
        for p_name in pages_to_visit:
            try:
                page_video.click(f"text={p_name}")
                time.sleep(3)
            except Exception:
                pass

        time.sleep(2)
        page_video.close()

        print(f"\n All screenshots saved to {OUTPUT_DIR}")
        browser.close()


if __name__ == "__main__":
    print("Playwright Demo Recorder")
    print("=" * 40)
    print(f"Make sure the Streamlit app is running at {BASE_URL}")
    print("Starting in 3 seconds...")
    time.sleep(1)
    run_demo()
