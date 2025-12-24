import marimo

__generated_with = "0.18.4"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from curl_cffi import requests
    import pickle
    import time
    from lxml import html
    import os
    return html, mo, os, pickle, requests, time


@app.cell
def _(os, pickle):
    ## Setup

    # Cookies
    def save_cookies(client):
        with open("cookies.pk", "wb") as f:
            pickle.dump(client.cookies.jar._cookies, f)

    def load_cookies():
        if not os.path.isfile("cookies.pk"):
            return None
        with open("cookies.pk", "rb") as f:
            return pickle.load(f)
    return load_cookies, save_cookies


@app.cell
def _():
    return


@app.cell
def _():
    def clean_title(alt_text):
        """
        Clean the title from alt text.

        Input: "The Acts of the Apostles epub file"
        Output: "The Acts of the Apostles"
        """
        # Remove format suffixes
        title = alt_text.replace(" epub file", "")
        title = title.replace(" pdf file", "")
        title = title.replace(" kindle file", "")
        title = title.replace(" zip archive", "")
        return title.strip()

    def sanitize_filename(title):
        """
        Convert title to safe filename.

        Input: "The Acts of the Apostles"
        Output: "The_Acts_of_the_Apostles.epub"
        """
        # Remove or replace invalid filename characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            title = title.replace(char, '_')

        # Replace spaces with underscores (optional, my personal preference)
        title = title.replace(' ', '_')

        # Ensure no multiple underscores
        title = '_'.join([val for val in title.split("_") if "" != val])

        # Add .epub extension
        return f"{title}.epub"

    def extract_epub_data(root):
        """
        Extract book data (title, URL) from parsed HTML.

        Returns: List of dictionaries with 'title', 'url', 'filename'
        """
        books = []

        # Find all epub download links
        epub_links = root.xpath("//a[@class='download-icon' and contains(@href, '.epub')]")

        for link in epub_links:
            # Get URL
            url = link.get('href')

            # Get title from img alt attribute
            alt_text = link.xpath(".//img/@alt")

            if alt_text:  # Make sure we found an alt attribute
                alt_text = alt_text[0]
                title = clean_title(alt_text)
                filename = sanitize_filename(title)

                books.append({
                    'title': title,
                    'url': url,
                    'filename': filename
                    })
        return books
    return (extract_epub_data,)


@app.cell
def _(os, time):
    def download_file(client, url, filepath, retry_count=3):
        """
        Download a file with retry logic.

        Returns: (success: bool, message: str, size: int)
        """
        # Check if file already exists
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            return True, f"⊙ Already exists", size

        # Try downloading with retries
        for attempt in range(retry_count):
            try:
                response = client.get(url)

                if response.status_code == 200:
                    # Save the file
                    with open(filepath, 'wb') as f:
                        f.write(response.content)

                    return True, f"✓ Downloaded", len(response.content)
                elif response.status_code == 404:
                    return False, f"✗ Not found (404)", 0
                else:
                    if attempt < retry_count - 1:
                        time.sleep(1)
                        continue
                    return False, f"✗ Failed (Status {response.status_code})", 0

            except Exception as e:
                if attempt < retry_count - 1:
                    time.sleep(1)
                    continue
                return False, f"✗ Error: {str(e)}", 0

        return False, "✗ Max retries exceeded", 0
    return (download_file,)


@app.cell
def _(load_cookies, os, requests, save_cookies):
    # Session
    # Book: https://whiteestate.org/books/egw-books/books/
    # Devotional: https://whiteestate.org/books/egw-books/devotionals/
    # Biography: https://whiteestate.org/books/egw-books/biography/

    link = "https://whiteestate.org/books/egw-books/biography/"
    client = requests.Session(impersonate="chrome")
    client.get(link)
    save_cookies(client)

    client = requests.Session(impersonate="chrome")
    client.cookies.jar._cookies.update(load_cookies())

    print(client.cookies.jar._cookies)

    r = client.get(link, )

    # Create a downloads folder
    output_dir = "download\\biographies"
    os.makedirs(output_dir, exist_ok=True)
    return client, output_dir, r


@app.cell
def _(html, r):
    # Parse the HTML data using lxml
    root = html.fromstring(r.text)
    return (root,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # XPATH SYNTAX QUICK REFERENCE

    ## Basic navigation

    - "//tag"                    # Find all <tag> elements anywhere in document
    - "/tag"                     # Find <tag> only as direct child of current node
    - ".//tag"                   # Find all <tag> elements within current element (relative)

    ## Attributes

    - "//tag[@attribute='value']"    # Find tags with specific attribute value
    - "//tag[@attribute]"            # Find tags that HAVE this attribute (any value)
    - "//tag/@href"                  # Get the href attribute directly (returns list of strings)

    ## Text content

    - "//tag/text()"            # Get text inside tag
    - "//tag//text()"           # Get all text within tag (including nested elements)

    ## Positional

    - "//tag[1]"                # First tag (XPath is 1-indexed)
    - "//tag[last()]"           # Last tag
    - "//tag[position() < 3]"   # First two tags

    ## Combining conditions

    - "//a[@class='download' and @href]"  # Links with class AND href attribute
    - "//div[@class='book']//a"           # Links inside divs with class="book"

    ## Partial matching

    - "//a[contains(@class, 'download')]"      # Class contains 'download'
    - "//a[starts-with(@href, 'http')]"       # href starts with 'http'
    - "//a[contains(@href, '.epub')]"         # href contains '.epub'
    """)
    return


@app.cell
def _(root):
    # Get All epub links
    epub_links = root.xpath("//a[contains(@href, '.epub')]/@href")
    return


@app.cell
def _(extract_epub_data, root):
    books = extract_epub_data(root)
    return (books,)


@app.cell
def _(books):
    books
    return


@app.cell
def _():
    return


@app.cell
def _(books, client, download_file, os, output_dir, time):
    # Download all books
    successful = 0
    failed = 0
    skipped = 0
    total_size = 0
    failed_books = []

    for i, book in enumerate(books, 1):
        # Create filepath
        filepath = os.path.join(output_dir, book['filename'])

        # Show progress
        print(f"[{i}/{len(books)}] {book['title']}")
        print(f"  Downloading... ", end="", flush=True)

        # Download
        success, message, size = download_file(client, book['url'], filepath)

        # Show result
        print(f"{message}", end="")
        if size > 0:
            print(f" ({size:,} bytes)")
        else:
            print()

        # Update counters
        if success:
            if "Already exists" in message:
                skipped += 1
            else:
                successful += 1
            total_size += size
        else:
            failed += 1
            failed_books.append(book)

        # Be nice to the server
        time.sleep(0.5)
        print()

    # Summary
    print("=" * 80)
    print(f"Download complete!")
    print(f"  Successfully downloaded: {successful}")
    print(f"  Already existed: {skipped}")
    print(f"  Failed: {failed}")
    print(f"  Total: {len(books)}")
    print(f"  Total size: {total_size:,} bytes ({total_size / (1024*1024):.2f} MB)")
    print(f"  Location: {os.path.abspath(output_dir)}")

    if failed_books:
        print(f"\nFailed downloads:")
        for book in failed_books:
            print(f"  - {book['title']}")
            print(f"    URL: {book['url']}")

    print("=" * 80)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
