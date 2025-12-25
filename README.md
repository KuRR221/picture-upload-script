# Photo Upload Script

A Python script for batch uploading photos to datateknologerna.org using Selenium WebDriver.

## Features

- Interactive command-line prompts for configuration
- CLI flags for non-interactive runs
- Batch uploading to avoid server timeouts
- Progress tracking with elapsed time
- Login validation
- Input validation and error handling
- Headless mode option
- Automatic driver cleanup
- Resume from a specific image (alphabetical order)

## Prerequisites

- Python 3.7 or higher
- Google Chrome browser

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/KuRR221/picture-upload-script.git
   cd picture-upload-script
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   On Linux/macOS:
   ```bash
   source .venv/bin/activate
   ```
   
   On Windows:
   ```bash
   .venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install selenium webdriver-manager
   ```

## Usage

### Interactive (prompts)

1. **Activate the virtual environment** (if not already activated)
   ```bash
   source .venv/bin/activate
   ```

2. **Run the script and follow prompts**
   ```bash
   python upload.py
   ```

   You will be asked for:
   - **Username** (hidden password prompt)
   - **Upload URL** (album admin upload page)
   - **Images directory** (folder with images)
   - **Batch size** (default: 10)
   - **Headless mode** (y/n)
   - Optional: **Start from specific image** (resume)

### Non-interactive (CLI flags)

Run with command-line options to skip prompts:

```bash
python upload.py \
  --username YOUR_USER \
  --upload-url https://datateknologerna.org/admin/archive/picturecollection/123/change/ \
  --images-dir /home/user/photos/event \
  --batch-size 10 \
  --headless \
  --start-from DSC_0032.JPG
```

Note: `--password` is supported but discouraged; prefer the secure prompt.

### Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python upload.py
```

## Options Explained

### Batch Size
- Controls how many images are uploaded in each batch
- Default: 10 images per batch
- Smaller batches are safer but slower
- Larger batches are faster but may cause timeouts

### Headless Mode
- `n` (default): Browser window opens and you can see the upload process
- `y`: Runs in the background without opening a browser window

### Start From (Resume)
- Resume uploads from a specific filename (e.g., `DSC_0032.JPG`).
- Images are sorted alphabetically; the script skips all files before the chosen name.
- If the filename is not found, you can retry or choose to start from the beginning.

## Example Session

```
==================================================
Photo Upload Script
==================================================
Username: myusername
Password: 
Upload URL: https://datateknologerna.org/admin/archive/picturecollection/123/change/
Images directory: /home/user/photos/event
Batch size (default 10): 14
Run in headless mode? (y/n, default n): n
Start from specific image? (y/n, default n): y
Enter filename to start from: DSC_0032.JPG
==================================================

[1/3] Logging in...
✓ Login successful

[2/3] Collecting images...
✓ Found 42 images
✓ Starting from 'IM0032.png' (skipping 12 images)

[3/3] Uploading images in batches of 15...

  Batch 1/3: Uploading 14 images...
  ✓ Batch complete (14/42 images uploaded)
  Elapsed: 1m 23s

  Batch 2/3: Uploading 14 images...
  ✓ Batch complete (28/42 images uploaded)
  Elapsed: 2m 41s

  Batch 3/3: Uploading 14 images...
  ✓ Batch complete (42/42 images uploaded)
  Elapsed: 3m 58s

==================================================
ALL DONE! Uploaded 42/42 images
Total time: 3m 58s
==================================================
```

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)

## Troubleshooting

**Login fails**: Check your username and password. Make sure you can log in manually through a browser.

**Directory not found**: Use the full absolute path to your images directory (e.g., `/home/user/photos`, not `~/photos`).

**Upload errors**: Try reducing the batch size. Some servers have limits on the number of files per upload.

**Chrome driver issues**: The script automatically downloads the correct ChromeDriver. Ensure you have Google Chrome installed.

**CLI not recognized**: Ensure you are running `python upload.py` from the project root, and that your venv is active.

**After-submit error handling**: If an error occurs after clicking upload, the script will ask whether the last image in the batch is visible on the page. Answer **y** to mark the batch complete (avoids double-upload), or **n** to retry that batch (up to the retry limit).

## Deactivating the Virtual Environment

When you're done, deactivate the virtual environment:
```bash
deactivate
