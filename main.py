# -*- coding: utf-8 -*-

import os
import sys
import json
import argparse
import time
import random
from curl_cffi import requests
from tqdm import tqdm
from user import User
from config import URL_BOOK_ENDPOINT

def load_cached_books(file_path):
    try:
        with open(file_path, 'r') as f:
            content = json.load(f)
        return content.get('data', [])
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return []

def main(argv):
    parser = argparse.ArgumentParser(description='PacktPub Library Downloader')
    parser.add_argument('-d', '--directory', help='Download directory', default='packt_downloads')
    parser.add_argument('-b', '--format', help='File format (pdf, epub, mobi)', default='pdf')
    args = parser.parse_args(argv)

    books = load_cached_books('books_cache.json')
    if not books:
        print("Cache empty. Please run fetch_books.py first.")
        return

    user = User("any", "any")
    # ENHANCED HEADERS: Adding missing browser integrity fields
    headers = user.get_header()
    headers.update({
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Upgrade-Insecure-Requests": "1",
        "Priority": "u=0, i"
    })

    download_path = os.path.expanduser(args.directory)
    if not os.path.exists(download_path):
        os.makedirs(download_path)

    print(f"Checking {len(books)} potential items for download...")

    for item in tqdm(books, desc="Processing"):
        details = item.get('simplifiedProduct', {})
        book_id = item.get('productId')
        title = details.get('title', 'Unknown').strip()
        pub_date = details.get('publicationDate', '') 
        
        if "[Video]" in title or not book_id:
            continue

        year = pub_date.split('-')[0] if pub_date else ""
        clean_title = title.replace(' ', '_').replace('/', '-').replace(':', '')
        standard_name = f"{clean_title}.{args.format}"
        year_name = f"{clean_title}_({year}).{args.format}" if year else None

        path_standard = os.path.join(download_path, standard_name)
        path_year = os.path.join(download_path, year_name) if year_name else None

        if os.path.exists(path_standard) or (path_year and os.path.exists(path_year)):
            continue

        final_save_path = path_year if path_year else path_standard
        url = URL_BOOK_ENDPOINT.format(book_id=book_id)

        # LONGER RANDOM DELAY: 10-25 seconds per book
        time.sleep(random.uniform(10, 25))

        try:
            # Switching back to Safari impersonation per user request
            r = requests.get(url, headers=headers, impersonate="safari17_0", stream=True, timeout=60)
            
            if r.status_code == 200:
                with open(final_save_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=16384):
                        if chunk: f.write(chunk)
            elif r.status_code == 500:
                tqdm.write(f" [!] Error 500 on {title}. Server rejected the request. Taking a 2-minute timeout...")
                time.sleep(120) 
            else:
                tqdm.write(f" [!] Error {r.status_code}: {title}. Check if session cookie expired.")
        
        except Exception as e:
            tqdm.write(f" [!] Failed {title}: {e}")

    print("\n✅ Library sync complete.")

if __name__ == "__main__":
    main(sys.argv[1:])
