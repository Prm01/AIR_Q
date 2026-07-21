import os, sys, time, subprocess, signal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo"
OUT.mkdir(exist_ok=True)

BASE_URL = "http://localhost:8501"

proc = subprocess.Popen(
    [sys.executable, "-m", "streamlit", "run", "app.py",
     "--server.port", "8501", "--server.headless", "true"],
    cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

try:
    import urllib.request
    for i in range(60):
        time.sleep(2)
        try:
            urllib.request.urlopen(f"{BASE_URL}/", timeout=5)
            print("Streamlit ready!")
            break
        except Exception:
            print(f"  waiting... ({i*2}s)")
    else:
        raise RuntimeError("Streamlit did not start")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        page = ctx.new_page()

        pages = [
            ("01_live_overview", "Live Overview"),
            ("02_forecast_attribution", "text=AQI Forecast"),
            ("03_geospatial_maps", "text=Geospatial Maps"),
            ("04_what_if_simulator", "text=What-If"),
            ("05_city_comparison", "text=City Comparison"),
            ("06_enforcement_intelligence", "text=Enforcement Intelligence"),
            ("07_health_advisory", "text=Health Advisory"),
        ]

        for name, target in pages:
            try:
                if target.startswith("text="):
                    page.click(target)
                else:
                    page.goto(BASE_URL, wait_until="networkidle")
                time.sleep(5)
                page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
                print(f"  {name}.png")
            except Exception as e:
                print(f"  {name} FAILED: {e}")

        page.select_option('select[aria-label="City"]', "Mumbai")
        time.sleep(5)
        page.screenshot(path=str(OUT / "07_mumbai_overview.png"), full_page=True)
        print("  07_mumbai_overview.png")

        browser.close()

    print(f"\nAll screenshots saved to {OUT}")
except Exception as e:
    print(f"Error: {e}")
finally:
    proc.kill()
    proc.wait()
