"""TS: alcance del token OIDC y lógica de test-selection / flaky-detection-context.

Investigación HackerOne (programa Mergify) sobre orgs propias. Imprime solo status y respuesta; el token se enmascara.
"""
import os

import requests

API = "https://api.mergify.com/v1"
UA = "h1-research (HackerOne)"


def exchange() -> str:
    r = requests.get(
        os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=https://api.mergify.com",
        headers={"Authorization": "bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]},
        timeout=30,
    )
    idt = r.json()["value"]
    print(f"::add-mask::{idt}")
    r = requests.post(f"{API}/ci/oidc/exchange", json={"id_token": idt}, headers={"User-Agent": UA}, timeout=30)
    print("EXCHANGE", r.status_code, r.text[:200] if r.status_code != 200 else "ok")
    tok = r.json()["token"]
    print(f"::add-mask::{tok}")
    return tok


def get(tok: str, label: str, path: str, params=None) -> None:
    r = requests.get(f"{API}{path}", params=params, headers={"Authorization": f"Bearer {tok}", "User-Agent": UA}, timeout=30)
    print(f"[{label}] GET {path} {params or ''} -> {r.status_code} {r.text[:500]}")


def main() -> None:
    tok = exchange()
    branch = os.environ["GITHUB_REF_NAME"]
    sha = os.environ["GITHUB_SHA"]
    a = "/ci/h1lab-mrg-a/repositories"
    # TS1: alcance por repo
    get(tok, "fdc-own", f"{a}/mq-test-a/flaky-detection-context")
    get(tok, "fdc-priv", f"{a}/h1-cfg-priv/flaky-detection-context")
    get(tok, "fdc-pub", f"{a}/h1-cfg-pub/flaky-detection-context")
    get(tok, "fdc-B", "/ci/h1lab-mrg-b/repositories/mq-test-b/flaky-detection-context")
    base = {"pipeline_name": "h1-traces", "job_name": "upload"}
    get(tok, "ts-own", f"{a}/mq-test-a/test-selection", {"branch": branch, "head_sha": sha, **base})
    get(tok, "ts-priv", f"{a}/h1-cfg-priv/test-selection", {"branch": branch, "head_sha": sha, **base})
    get(tok, "ts-B", "/ci/h1lab-mrg-b/repositories/mq-test-b/test-selection", {"branch": branch, "head_sha": sha, **base})
    # TS2: lógica del subset (qué razones devuelve según branch/sha)
    get(tok, "ts-mqbranch", f"{a}/mq-test-a/test-selection", {"branch": "mergify/merge-queue/h1test", "head_sha": sha, **base})
    get(tok, "ts-otherbranch", f"{a}/mq-test-a/test-selection", {"branch": "t1-feature", "head_sha": sha, **base})
    get(tok, "ts-nosha", f"{a}/mq-test-a/test-selection", {"branch": branch, "head_sha": "0" * 40, **base})
    get(tok, "ts-missing", f"{a}/mq-test-a/test-selection")


if __name__ == "__main__":
    main()
