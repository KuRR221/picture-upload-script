from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from contextlib import contextmanager
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional
import argparse
import logging
import sys
import time
import getpass

# ----------------------
# CONFIGURATION
# ----------------------
LOGIN_URL = "https://datateknologerna.org/members/login/"
BATCH_SIZE = 10 # safe default batch size
# ----------------------

ALLOWED_EXTS = (".jpg", ".jpeg", ".png")


@dataclass
class Config:
    username: str
    password: str
    upload_url: str
    images_dir: Path
    batch_size: int
    headless: bool
    start_from: Optional[str]

def format_time(seconds):
    """Format seconds into minutes and seconds."""
    mins, secs = divmod(int(seconds), 60)
    return f"{mins}m {secs}s"

def wait_for_page_load(driver, timeout=60):
    """Wait until the page is fully loaded."""
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )

@contextmanager
def get_driver(headless=False):
    """Context manager for Chrome WebDriver."""
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    if headless:
        options.add_argument("--headless")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    try:
        yield driver
    finally:
        driver.quit()


def prompt_yes_no(message: str, default: bool = False) -> bool:
    """Prompt a yes/no question, returning a boolean."""
    default_char = "y" if default else "n"
    while True:
        resp = input(f"{message} (y/n, default {default_char}): ").strip().lower()
        if resp == "":
            return default
        if resp in ("y", "yes"):
            return True
        if resp in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")


def parse_config() -> Config:
    """Parse CLI args with interactive fallbacks."""
    parser = argparse.ArgumentParser(description="Batch upload photos to datateknologerna.org")
    parser.add_argument("--username", help="Login username")
    parser.add_argument("--password", help="Login password (use with caution)")
    parser.add_argument("--upload-url", help="Admin upload page URL")
    parser.add_argument("--images-dir", help="Directory containing images")
    parser.add_argument("--batch-size", type=int, help=f"Images per batch (default {BATCH_SIZE})")
    parser.add_argument("--headless", action="store_true", help="Run Chrome in headless mode")
    parser.add_argument("--start-from", help="Filename to start from (e.g., IM0032.png)")

    args = parser.parse_args()

    print("Photo Upload Script")

    username = (args.username or input("Username: ")).strip()
    if not username:
        print("Error: Username cannot be empty.")
        sys.exit(1)

    password = args.password or getpass.getpass("Password: ")
    if not password:
        print("Error: Password cannot be empty.")
        sys.exit(1)

    upload_url = (args.upload_url or input("Upload URL: ")).strip()
    if not upload_url:
        print("Error: Upload URL cannot be empty.")
        sys.exit(1)

    images_dir_str = (args.images_dir or input("Images directory: ")).strip()
    if not images_dir_str:
        print("Error: Images directory cannot be empty.")
        sys.exit(1)
    images_dir = Path(images_dir_str).expanduser().resolve()
    if not images_dir.is_dir():
        print(f"Error: Directory '{images_dir}' does not exist.")
        sys.exit(1)

    if args.batch_size is not None:
        batch_size = args.batch_size
    else:
        batch_input = input(f"Batch size (default {BATCH_SIZE}): ").strip()
        try:
            batch_size = int(batch_input) if batch_input else BATCH_SIZE
            if batch_size <= 0:
                raise ValueError
        except ValueError:
            print("Error: Batch size must be a positive integer.")
            sys.exit(1)

    headless = args.headless if args.headless else prompt_yes_no("Run in headless mode?", default=False)

    # Start-from: use arg if provided, else prompt optionally later after listing files
    start_from = args.start_from

    # end of initial configuration output
    return Config(
        username=username,
        password=password,
        upload_url=upload_url,
        images_dir=images_dir,
        batch_size=batch_size,
        headless=headless,
        start_from=start_from,
    )


def login(driver: webdriver.Chrome, username: str, password: str) -> bool:
    """Log into the site, returning True on success."""
    driver.get(LOGIN_URL)
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.NAME, "username")))
    driver.find_element(By.NAME, "username").send_keys(username)
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']").click()

    # Wait for login to process: either the login form disappears or URL changes
    try:
        WebDriverWait(driver, 10).until_not(EC.presence_of_element_located((By.NAME, "username")))
    except Exception:
        pass

    return "login" not in driver.current_url.lower()


def collect_images(images_dir: Path, start_from: Optional[str]) -> List[Path]:
    """Collect and sort image files, optionally starting from a given filename."""
    files = sorted([p for p in images_dir.iterdir() if p.is_file() and p.suffix.lower() in ALLOWED_EXTS], key=lambda x: x.name.lower())
    if not files:
        print(f"Error: No images found in '{images_dir}'.")
        sys.exit(1)

    print(f"Found {len(files)} images")

    if start_from:
        # Find index; if not found, offer retry or start from beginning
        while True:
            try:
                idx = next(i for i, p in enumerate(files) if p.name == start_from)
                if idx > 0:
                    print(f"Starting from '{start_from}' (skipping {idx} images)")
                return files[idx:]
            except StopIteration:
                print(f"Error: '{start_from}' not found in directory.")
                choice = input("Try again or start from beginning? (t/b): ").strip().lower()
                if choice == "b":
                    print("Starting from beginning")
                    return files
                start_from = input("Enter filename to start from: ").strip()

    # No start-from provided
    # Ask optionally
    if prompt_yes_no("Start from specific image?", default=False):
        while True:
            name = input("Enter filename to start from: ").strip()
            if not name:
                print("Error: Filename cannot be empty.")
                continue
            try:
                idx = next(i for i, p in enumerate(files) if p.name == name)
                if idx > 0:
                    print(f"Starting from '{name}' (skipping {idx} images)")
                return files[idx:]
            except StopIteration:
                print(f"Error: '{name}' not found in directory.")
                choice = input("Try again or start from beginning? (t/b): ").strip().lower()
                if choice == "b":
                    print("Starting from beginning")
                    return files
                # else loop and try again

    return files


def upload_images(driver: webdriver.Chrome, upload_url: str, files: List[Path], batch_size: int, start_time: float, max_retries: int = 2) -> int:
    """Upload images in batches, returning total uploaded count."""
    print(f"Uploading images in batches of {batch_size}...")
    total_uploaded = 0
    total_batches = (len(files) + batch_size - 1) // batch_size

    for i in range(0, len(files), batch_size):
        batch = files[i:i + batch_size]
        batch_num = i // batch_size + 1
        print(f"Batch {batch_num} of {total_batches}: Uploading {len(batch)} images...")

        attempts = 0
        while attempts <= max_retries:
            submitted = False
            try:
                driver.get(upload_url)
                WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.ID, "id_images")))
                file_input = driver.find_element(By.ID, "id_images")
                file_input.send_keys("\n".join(str(p) for p in batch))

                submit_btn = driver.find_element(By.CSS_SELECTOR, "input[name='_continue']")
                submit_btn.click()
                submitted = True

                # Wait for page load
                WebDriverWait(driver, 20).until(lambda d: d.execute_script("return document.readyState") == "complete")

                total_uploaded += len(batch)
                print(f"Batch complete ({total_uploaded}/{len(files)} images uploaded)")
                print(f"Elapsed: {format_time(time.time() - start_time)}")
                break
            except Exception as e:
                attempts += 1
                if submitted:
                    last_name = batch[-1].name
                    print(f"Upload may have succeeded but confirmation failed: {e}")
                    if prompt_yes_no(f"  Do you see the last image '{last_name}' on the page?", default=True):
                        total_uploaded += len(batch)
                        print(f"Marking batch as complete ({total_uploaded}/{len(files)} images uploaded)")
                        print(f"Elapsed: {format_time(time.time() - start_time)}")
                        break
                    else:
                        if attempts > max_retries:
                            print(f"Could not confirm upload for batch {batch_num}. Skipping after {attempts} attempts.")
                            break
                        wait_for = min(10, 2 * attempts)
                        print(f"Retrying batch (attempt {attempts}/{max_retries}) in {wait_for}s...")
                        time.sleep(wait_for)
                        continue

                if attempts > max_retries:
                    print(f"Error uploading batch {batch_num}: {e}")
                    print("Skipping this batch and continuing...")
                    break
                else:
                    wait_for = min(10, 2 * attempts)
                    print(f"Upload error before submit: {e}. Retrying in {wait_for}s (attempt {attempts}/{max_retries})...")
                    time.sleep(wait_for)

    return total_uploaded

def main() -> int:
    # Basic logging setup
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    cfg = parse_config()
    start_time = time.time()

    try:
        with get_driver(headless=cfg.headless) as driver:
            # Login
            print("Logging in...")
            if not login(driver, cfg.username, cfg.password):
                print("Error: Login failed. Please check your credentials.")
                return 1
            print("Login successful")

            # Collect images (with optional start-from)
            print("Collecting images...")
            files = collect_images(cfg.images_dir, cfg.start_from)

            # Upload
            uploaded = upload_images(driver, cfg.upload_url, files, cfg.batch_size, start_time)

            print("All done.")
            print(f"Uploaded {uploaded}/{len(files)} images")
            print(f"Total time: {format_time(time.time() - start_time)}")
            return 0

    except KeyboardInterrupt:
        print("\n\nUpload interrupted by user.")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
