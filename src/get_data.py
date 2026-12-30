"""Download the synthetic seed workbook into data/ and check that it is the right file."""
import hashlib
import logging
import sys
import urllib.request

from load import RELEASE, ROOT, WORKBOOK

SHA256 = "752df992ee1749a61dbeaaef37da3cfd9961dba74dd8aad943606de06eba2f99"
log = logging.getLogger("get_data")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    path = ROOT / "data" / WORKBOOK
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        log.info("Downloading %s", RELEASE)
        with urllib.request.urlopen(RELEASE, timeout=120) as r:
            content = r.read()
        if hashlib.sha256(content).hexdigest() != SHA256:
            sys.exit("The download is not the agreed workbook. Nothing was saved.")
        path.write_bytes(content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        sys.exit(f"{path} is not the agreed workbook. Delete it and run this again.")
    log.info("Ready: %s", path)
