import requests
import os
import hashlib
from urllib.parse import urlparse

def get_filename_from_url(url):
    """Extract filename from URL or generate one if missing."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    return filename if filename else "downloaded_image.jpg"

def get_file_hash(filepath):
    """Generate SHA256 hash for a file to detect duplicates."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def fetch_image(url, save_dir, seen_hashes):
    """Fetch image from a single URL with error handling."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Handle bad responses

        # Check content type to ensure it's an image
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipping {url} (not an image)")
            return

        # Determine filename
        filename = get_filename_from_url(url)
        filepath = os.path.join(save_dir, filename)

        # Prevent overwriting by renaming if file exists
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(filepath):
            filepath = os.path.join(save_dir, f"{base}_{counter}{ext}")
            counter += 1

        # Save image in binary mode
        with open(filepath, "wb") as f:
            f.write(response.content)

        # Check for duplicates via hash
        file_hash = get_file_hash(filepath)
        if file_hash in seen_hashes:
            print(f"✗ Duplicate detected, removing: {filename}")
            os.remove(filepath)
            return
        seen_hashes.add(file_hash)

        print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ An unexpected error occurred for {url}: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Get multiple URLs from user
    urls = input("Please enter image URLs (comma separated): ").split(",")

    # Create directory if it doesn't exist
    save_dir = "Fetched_Images"
    os.makedirs(save_dir, exist_ok=True)

    # Track seen image hashes to avoid duplicates
    seen_hashes = set()

    # Process each URL
    for url in [u.strip() for u in urls if u.strip()]:
        fetch_image(url, save_dir, seen_hashes)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()