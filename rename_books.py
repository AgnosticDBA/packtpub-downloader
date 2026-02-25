import os
import json

def rename_to_year_format(directory, cache_file):
    directory = os.path.expanduser(directory)

    if not os.path.exists(cache_file):
        print("Cache file not found.")
        return

    with open(cache_file, 'r') as f:
        cache_data = json.load(f).get('data', [])

    # Create a mapping of Title (sanitized) to Publication Year
    # We sanitize titles the same way we did in main.py
    title_to_year = {}
    for item in cache_data:
        details = item.get('simplifiedProduct', {})
        title = details.get('title', '').strip()
        pub_date = details.get('publicationDate', '')

        if title and pub_date:
            clean_title = title.replace(' ', '_').replace('/', '-').replace(':', '')
            year = pub_date.split('-')[0] # Extracts '2024' from '2024-12-10'
            title_to_year[clean_title] = year

    print(f"Loaded {len(title_to_year)} title-to-year mappings.")

    # Iterate through the files in the directory
    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    renamed_count = 0

    for filename in files:
        # Strip the .pdf extension to match the title
        base_name = filename.rsplit('.', 1)[0]

        if base_name in title_to_year:
            year = title_to_year[base_name]
            new_name = f"{base_name}_({year}).pdf"

            old_path = os.path.join(directory, filename)
            new_path = os.path.join(directory, new_name)

            try:
                os.rename(old_path, new_path)
                print(f"✅ Renamed: {filename} -> {new_name}")
                renamed_count += 1
            except Exception as e:
                print(f"❌ Failed to rename {filename}: {e}")

    print(f"\nFinished! Renamed {renamed_count} files.")

if __name__ == "__main__":
    rename_to_year_format("~/Desktop/packt", "books_cache.json")
