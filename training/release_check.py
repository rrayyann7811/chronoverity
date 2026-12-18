"""Exercise the public mock demo against a running native or Compose stack."""

import json
import logging
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)
API = "http://localhost:8000/api/"


def check() -> None:
    with urlopen("http://localhost:3000", timeout=90) as response:
        if b"ChronoVerity" not in response.read():
            raise RuntimeError("Missing frontend")
    with urlopen(API + "health", timeout=30) as response:
        health = json.load(response)
    if not (
        health["index_ready"]
        and health["status"] == "ok"
        and health["llm_provider"] == "mock"
        and health["status_mode"] == "hybrid"
    ):
        raise RuntimeError("Expected an indexed mock hybrid server")
    logger.info("Health OK, index ready, mock hybrid")
    with urlopen(API + "examples", timeout=30) as response:
        examples = json.load(response)
    seen = set()
    for example in examples:
        status = example["status"]
        if status in seen:
            continue

        body = {k: example[k] for k in ("question", "as_of")}
        request = Request(
            API + "ask", json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        with urlopen(request, timeout=900) as response:
            answer = json.load(response)
        logger.info("%s -> %s", status, answer["status"])
        if (
            answer["status"] != status
            or not answer["status_decision"]["classifier_status"]
            or not answer["answer"]
        ):
            raise RuntimeError(f"Unexpected response for {status}")
        seen.add(status)
    if len(seen) != 6:
        raise RuntimeError("Incomplete demo coverage")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    check()
