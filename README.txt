FIELDNOTES | DPI 852M
Open index.html in a browser or visit the GitHub Pages site once Pages is enabled. Saves are browser-local and may reset if you move the file. The ten starter headlines are paraphrases. The Dec. 26 source-directory snapshot has 36 links from 33 publishers. It is not an exhaustive live feed. OpenTools uses its update date.

For updates, open a terminal in the extracted folder with Python 3.10+ installed. On Windows use py instead of python3.
python3 -m pip install playwright
python3 -m playwright install chromium
python3 refresh.py --watch

Leave running for six-hour checks. Stop with Ctrl+C. Omit --watch for a single check. Reload the HTML after each check. The updater modifies the local HTML only.

The directory is a snapshot of the spreadsheet. It checks public pages, using Substack archives for the newsletters. It looks at up to 15 matching links per listing, retaining previous entries. No pagination, login, or paywall bypass. Some sites may block automated requests; if so, open their directory link. Several broad publishers are filtered by AI-related headline terms. The email digest is separate. The individual Stanford link is a reference. Counts are matches, including previously seen links. Changes in markup, access limits and redirects can cause omissions or unrelated links. Verify dates and headlines before class. New prompts are selected by headline keywords.
