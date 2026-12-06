import html as html_lib
import os
import re
import sys
import time
from urllib.parse import urljoin, urlparse
from curl_cffi import requests


def resolve_buzzheavier(session: requests.Session, page_url: str) -> list[str]:
    print(f"[Buzzheavier] Resolving page: {page_url}")
    resp = session.get(page_url, timeout=30, allow_redirects=True)
    resp.raise_for_status()

    matches = re.findall(r'hx-get="([^"]*?/download\?t=[^"]+)"', resp.text)
    if not matches:
        raise RuntimeError("Buzzheavier signed hx-get download path not found in HTML.")

    headers = {
        "HX-Request": "true",
        "HX-Current-URL": page_url,
        "Referer": page_url,
        "Accept": "*/*",
    }

    direct_urls = []
    for raw_path in matches:
        dl_url = urljoin(page_url, html_lib.unescape(raw_path))
        print(f"[Buzzheavier] Requesting signed endpoint...")
        r = session.get(dl_url, headers=headers, timeout=30, allow_redirects=False)
        redir = r.headers.get("hx-redirect") or r.headers.get("location")
        if redir and redir.rstrip("/") != page_url.rstrip("/"):
            final_url = urljoin(page_url, redir)
            if final_url not in direct_urls:
                direct_urls.append(final_url)

    if not direct_urls:
        raise RuntimeError("Buzzheavier returned self-redirect or empty HX-Redirect.")

    print(f"[Buzzheavier] Resolved {len(direct_urls)} direct CDN link(s).")
    return direct_urls


def stream_download(session: requests.Session, target_url: str, dest_path: str) -> None:
    print("[Download] Starting stream...")
    with session.get(target_url, stream=True, timeout=(30, 300), allow_redirects=True) as r:
        r.raise_for_status()
        ctype = (r.headers.get("content-type") or "").lower()
        if "text/html" in ctype:
            raise RuntimeError(f"Received HTML instead of ISO (content-type: {ctype})")

        total = int(r.headers.get("content-length") or 0)
        downloaded = 0
        next_log = 250 * 1024 * 1024

        tmp_path = dest_path + ".part"
        with open(tmp_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                f.write(chunk)
                downloaded += len(chunk)
                if downloaded >= next_log:
                    mb = downloaded / (1024 * 1024)
                    if total > 0:
                        pct = (downloaded / total) * 100
                        print(f"[Download] {mb:.0f} MB ({pct:.1f}%)")
                    else:
                        print(f"[Download] {mb:.0f} MB")
                    next_log += 250 * 1024 * 1024

        if downloaded < 1024 * 1024 * 1024:
            raise RuntimeError(f"Downloaded file too small ({downloaded} bytes).")

        os.replace(tmp_path, dest_path)
        print(f"[Download] Completed: {dest_path} ({downloaded / (1024 ** 3):.2f} GB)")


def download_from_source(source_url: str, dest_path: str) -> None:
    is_buzz = "buzzheavier.com" in urlparse(source_url).netloc.lower()

    for attempt in range(1, 4):
        session = requests.Session(impersonate="chrome")
        try:
            targets = resolve_buzzheavier(session, source_url) if is_buzz else [source_url]
            last_target_err = None
            for idx, target_url in enumerate(targets, start=1):
                try:
                    print(f"[Attempt {attempt}/3] Target {idx}/{len(targets)}")
                    stream_download(session, target_url, dest_path)
                    return
                except Exception as exc:
                    print(f"[Attempt {attempt}/3] Target {idx} failed: {exc}")
                    last_target_err = exc
            raise RuntimeError(last_target_err)
        except Exception as exc:
            print(f"[Attempt {attempt}/3] Source error: {exc}")
            if os.path.exists(dest_path + ".part"):
                os.remove(dest_path + ".part")
            if attempt < 3:
                time.sleep(15)
            else:
                raise


def main():
    if len(sys.argv) < 3:
        print("Usage: download_iso.py <dest_path> <primary_url> [fallback_url]")
        sys.exit(1)

    dest_path = sys.argv[1]
    urls = [u.strip() for u in sys.argv[2:] if u and u.strip()]

    last_err = None
    for idx, url in enumerate(urls, start=1):
        print(f"=== Source {idx}/{len(urls)}: {url} ===")
        try:
            download_from_source(url, dest_path)
            return
        except Exception as err:
            print(f"Source {idx} failed: {err}")
            last_err = err

    raise SystemExit(f"All download sources failed. Last error: {last_err}")


if __name__ == "__main__":
    main()
