"""Fetch the large locked Linux CPU wheel in independently retryable ranges."""

import hashlib
import logging
import platform
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.client import HTTPException
from pathlib import Path
from urllib.parse import unquote
from urllib.request import Request, urlopen

BLOCK = 4 * 1024 * 1024
logger = logging.getLogger(__name__)


def fetch(url: str, size: int, start: int) -> bytes:
    end = min(start + BLOCK, size) - 1
    request = Request(url, headers={"Range": f"bytes={start}-{end}"})
    for attempt in range(4):
        try:
            with urlopen(request, timeout=45) as response:
                if response.status != 206:
                    raise ValueError("Range requests unavailable")
                block = response.read()
                if len(block) != end - start + 1:
                    raise OSError("Truncated response")
                return block
        except (OSError, HTTPException):
            if attempt == 3:
                raise
            time.sleep(2**attempt)
    raise RuntimeError("Download attempts exhausted")


def main() -> None:
    lock = tomllib.loads(Path("uv.lock").read_text())
    abi = f"cp{sys.version_info.major}{sys.version_info.minor}"
    for package in lock["package"]:
        if package["name"] != "torch":
            continue
        for wheel in package["wheels"]:
            url = wheel["url"]
            if f"-{abi}-{abi}-manylinux" not in url or not url.endswith(
                f"_{platform.machine()}.whl"
            ):
                continue
            with urlopen(Request(url, method="HEAD"), timeout=30) as response:
                size = int(response.headers["Content-Length"])
            path = Path("/tmp/wheels") / unquote(url.split("/")[-1])
            digest = hashlib.sha256()
            with ThreadPoolExecutor(max_workers=6) as pool, path.open("wb") as out:
                for block in pool.map(partial(fetch, url, size), range(0, size, BLOCK)):
                    digest.update(block)
                    out.write(block)
            if "sha256:" + digest.hexdigest() != wheel["hash"]:
                raise RuntimeError("CPU wheel checksum mismatch")
            logger.info("Verified %s", path.name)
            return
    raise ValueError("No matching Linux wheel")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        main()
    except (OSError, HTTPException, ValueError, TypeError) as exc:
        logger.warning("Using normal uv download after %s", type(exc).__name__)
        sys.exit(1)
