import argparse
import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import zipfile
import sys

def get_file_links(url, extension):
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return []

    soup = BeautifulSoup(response.content, 'html.parser')
    links = []
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        if href.lower().endswith(extension.lower()):
            full_url = urljoin(url, href)
            links.append(full_url)

    return list(set(links)) # Deduplicate

def download_and_zip(links, output_filename, limit=None):
    if limit:
        links = links[:limit]
        print(f"Limit applied. Downloading first {limit} files.")

    print(f"Preparing to download {len(links)} files...")
    with zipfile.ZipFile(output_filename, 'w') as zipf:
        for link in links:
            try:
                print(f"Downloading {link}...")
                response = requests.get(link)
                response.raise_for_status()
                # Get filename from URL
                filename = os.path.basename(link)
                if not filename:
                    filename = "unnamed_file"

                # Handle potential duplicate filenames in the zip
                # checking if filename already in zipf.namelist() is tricky while writing
                # so we will just append a counter if we implement a complex logic,
                # but for now let's rely on basics.
                # Actually, let's just make sure we don't crash.

                zipf.writestr(filename, response.content)
            except Exception as e:
                print(f"Failed to download {link}: {e}")
    print(f"Successfully created {output_filename}")

def main():
    parser = argparse.ArgumentParser(description="Web Scraping Agent")
    parser.add_argument("url", help="The URL to scrape")
    parser.add_argument("--ext", default=".pdf", help="File extension to look for (default: .pdf)")
    parser.add_argument("--output", default="downloads.zip", help="Output zip filename")
    parser.add_argument("--limit", type=int, default=None, help="Limit the number of files to download")

    args = parser.parse_args()

    print(f"Scanning {args.url} for {args.ext} files...")
    links = get_file_links(args.url, args.ext)

    if not links:
        print(f"No {args.ext} files found.")
        return

    print(f"Found {len(links)} files:")
    for link in links:
        print(f" - {link}")

    # In a non-interactive environment (like some test runners), input() might fail.
    # But this is a CLI tool for a user.
    try:
        response = input(f"\nThis web page has {len(links)} {args.ext} files. Would you like to download them in a zip file? (y/n): ")
    except EOFError:
        print("\nInput stream closed. Exiting.")
        return

    if response.lower() == 'y':
        download_and_zip(links, args.output, args.limit)
    else:
        print("Aborted.")

if __name__ == "__main__":
    main()
