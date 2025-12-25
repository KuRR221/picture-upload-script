from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os
import time

# ----------------------
# CONFIGURATION
# ----------------------
LOGIN_URL = "https://datateknologerna.org/members/login/"
UPLOAD_URL = ""     # replace with link to album admin upload page
USERNAME = ""       # your datateknologerna.org username
PASSWORD = ""       # your datateknologerna.org password
IMAGES_DIR = ""     # path to directory with images to upload
BATCH_SIZE = 10     # safe batch size
# ----------------------

def wait_for_page_load(driver, timeout=60):
    """Wait until the page is fully loaded."""
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )

def main():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    # start timer for total elapsed time reporting
    start_time = time.time()

    # --------------------------
    # LOGIN
    # --------------------------
    driver.get(LOGIN_URL)
    wait_for_page_load(driver)

    driver.find_element(By.NAME, "username").send_keys(USERNAME)
    driver.find_element(By.NAME, "password").send_keys(PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']").click()

    wait_for_page_load(driver)

    # --------------------------
    # COLLECT IMAGES
    # --------------------------
    all_files = [
        os.path.join(IMAGES_DIR, f)
        for f in os.listdir(IMAGES_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    print(f"Found {len(all_files)} images.")

    # --------------------------
    # UPLOAD IN BATCHES
    # --------------------------
    for i in range(0, len(all_files), BATCH_SIZE):
        batch = all_files[i:i+BATCH_SIZE]
        print(f"\nUploading batch {i//BATCH_SIZE + 1}: {len(batch)} images")

        driver.get(UPLOAD_URL)
        wait_for_page_load(driver)

        # Upload files
        file_input = driver.find_element(By.ID, "id_images")
        file_input.send_keys("\n".join(batch))

        # Click "Spara och fortsätt redigera"
        submit_btn = driver.find_element(By.CSS_SELECTOR, "input[name='_continue']")
        submit_btn.click()

        # Wait for the server to finish processing the upload
        wait_for_page_load(driver)

        print("Batch finished.")
        # report elapsed time since start in minutes and seconds
        elapsed = int(time.time() - start_time)
        mins, secs = divmod(elapsed, 60)
        print(f"Elapsed time: {mins}m {secs}s")

    print("\nALL DONE!")
    # total elapsed time
    total_elapsed = int(time.time() - start_time)
    t_mins, t_secs = divmod(total_elapsed, 60)
    print(f"Total elapsed time: {t_mins}m {t_secs}s")
    driver.quit()


if __name__ == "__main__":
    main()
