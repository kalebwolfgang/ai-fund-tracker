"""WisdomTree home test.

Double-click this file. It asks WisdomTree for one fund page and one
holdings file (WTAI), then tells you in plain words whether it worked.
It doesn't save or change anything on your computer.
"""

import json
import urllib.error
import urllib.request

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

PAGE = "https://www.wisdomtree.com/us/products/megatrends/wtai"
FEED = "https://www.wisdomtree.com/api/fund-holdings/30084865"


def ask(url, accept):
    req = urllib.request.Request(url, headers={**HEADERS, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def main():
    print("Testing WisdomTree from this computer...\n")
    ok = True

    status, body = ask(PAGE, "text/html,application/xhtml+xml,*/*;q=0.8")
    if status == 200 and "Shares Outstanding" in body:
        print("1. Fund page:      WORKED")
    else:
        ok = False
        why = "Cloudflare blocked it" if "Just a moment" in body else f"answer {status}"
        print(f"1. Fund page:      BLOCKED ({why})")

    status, body = ask(FEED, "application/json, text/plain, */*")
    try:
        data = json.loads(body) if status == 200 else None
    except ValueError:
        data = None
    if data:
        print(f"2. Holdings file:  WORKED ({len(data)} lines, dated {data[0].get('dt', '?')[:10]})")
    else:
        ok = False
        why = "Cloudflare blocked it" if "Just a moment" in body else f"answer {status}"
        print(f"2. Holdings file:  BLOCKED ({why})")

    print()
    if ok:
        print("RESULT: It works from your computer. Tell Claude 'it worked'.")
    else:
        print("RESULT: WisdomTree blocked this computer too. Tell Claude what it says above.")


if __name__ == "__main__":
    main()
    input("\nPress Enter to close this window.")
