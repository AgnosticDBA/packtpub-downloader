# 📖 Packt Pub Downloader: Session Summary & Documentation

## 📝 The Story

Today, we tackled the challenge of backing up a personal Packt library containing **239 items**. We encountered three major technical hurdles:

1. **Lazy Loading & Pagination:** The library website only loads 24 books at a time. We overcame this by building a "Network Collector" script using Playwright that "sniffed" API responses as we manually clicked through the page numbers.
2. **Cloudflare 403 Forbidden:** The download server uses strict TLS fingerprinting and session validation. We bypassed this by implementing **Safari 17.0 impersonation** via `curl_cffi` and injecting the **full browser cookie string** into the headers.
3. **Python Syntax Errors:** Complex JSON structures within cookies caused crashes. We resolved this by using **Python Triple Quotes (`"""`)** to safely wrap the header strings.

------

## 🚀 Final System Architecture

### 1. `fetch_books.py` (The Collector)

Used to generate `books_cache.json`.

- **Method:** Launches a headed browser, listens for `entitlements-v2` API calls, and merges results from every page clicked.
- **Result:** Captured a list of 216 download-eligible products.

### 2. `user.py` (The Identity)

The core of the bypass logic.

- **Requirement:** Requires the full `Cookie` and `Authorization` strings copied directly from a real browser "Download" request.
- **Security:** Mimics a high-trust Safari browser signature.

### 3. `main.py` (The Downloader)

- **Logic:** Iterates through the cache, filters out `[Video]` titles, cleans filenames for the OS, and streams the PDF data to disk.
- **Result:** Successfully generated **152 PDF files**.

### 4. `verify.py` (Integrity Check)

- **Purpose:** Ensures no "fake" 1KB error pages were saved as PDFs.
- **Logic:** Flags any file under 50KB for deletion and re-download.

------

## 💡 Maintenance & Troubleshooting

- **Session Expiry:** Packt sessions usually expire in 24 hours. If `main.py` starts throwing `Status 403`, refresh the browser and update the `RAW_COOKIE` in `user.py`.
- **Missing Files:** Total count (216) vs Downloaded count (152) is due to "Video" or "Exam Prep" content that does not offer a PDF download.
- **File Naming:** Filenames are automatically sanitized (spaces to underscores, removing illegal characters) to ensure compatibility with Mac/Linux/Windows.

------

It was a great "cat and mouse" game with the server security, and I'm glad we won! Feel free to reach out if you add more books to your collection and need to tweak the scripts. **Happy reading!**