"""add. 124 item 1: the effective proposer request timeout in the pinned client stack (no network).

Builds ChatOpenAI exactly as harness 9bb4168 ``langchain_client.py`` does for provider ``llamacpp``
(no ``timeout`` kwarg, ``max_retries=0``) and prints the client and per-request timeouts.
"""
import json
import sys

# run as: <CPython 3.11> -S -B -I timeout_probe.py <harness venv site-packages> (read-only, as add. 80)
sys.path.insert(0, sys.argv[1])
from importlib.metadata import version  # noqa: E402

import httpx
import openai
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="fixture", base_url="http://127.0.0.1:9/v1", temperature=0.0, seed=1,
                 api_key="sk-no-key-required", max_retries=0)
root = llm.root_client
req = root._build_request(openai._models.FinalRequestOptions.construct(
    method="post", url="/chat/completions", json_data={}))
print(json.dumps({
    "versions": {p: version(p) for p in ("openai", "langchain-openai", "httpx")},
    "llm.request_timeout": repr(llm.request_timeout),
    "openai.DEFAULT_TIMEOUT": repr(openai._constants.DEFAULT_TIMEOUT),
    "root_client.timeout": repr(root.timeout),
    "root_client.max_retries": root.max_retries,
    "httpx_client.timeout": repr(root._client.timeout),
    "per_request_timeout_extension": repr(req.extensions.get("timeout")),
    "unbounded": root.timeout is None,
}, indent=1))
