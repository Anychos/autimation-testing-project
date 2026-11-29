import json
import shlex
from typing import Any

import allure
from httpx import URL, Headers, Request, Response

REDACTED = "[REDACTED]"
SENSITIVE_FIELDS = {
    "api_key",
    "authorization",
    "client_secret",
    "cookie",
    "confirmation",
    "set_cookie",
    "session",
    "session_id",
}


def is_sensitive(name: str) -> bool:
    name = name.lower().replace("-", "_")
    return name in SENSITIVE_FIELDS or "password" in name or "token" in name


def redact_json(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: REDACTED if is_sensitive(key) or key == "input" else redact_json(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_json(item) for item in value]
    return value


def format_body(body: bytes, *, indent: int | None = None) -> str:
    if not body:
        return ""
    try:
        value = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return body.decode("utf-8", errors="replace")
    return json.dumps(redact_json(value), ensure_ascii=True, indent=indent)


def report_url(url: URL) -> str:
    cleaned = url.copy_with(username=None, password=None, fragment=None)
    if any(is_sensitive(key) for key in cleaned.params):
        cleaned = cleaned.copy_with(
            params=[
                (key, REDACTED if is_sensitive(key) else value)
                for key, value in cleaned.params.multi_items()
            ]
        )
    return str(cleaned)


def report_headers(headers: Headers) -> list[tuple[str, str]]:
    return [
        (key, REDACTED if is_sensitive(key) else value)
        for key, value in headers.multi_items()
    ]


def attach_request(request: Request) -> None:
    url = report_url(request.url)
    args = ["curl", "--request", request.method, "--url", url]
    for name, value in report_headers(request.headers):
        if name != "content-length":
            args.extend(["--header", f"{name}: {value}"])
    body = format_body(request.content)
    if body:
        args.extend(["--data-raw", body])
    allure.attach(
        shlex.join(args),
        name=f"Request · cURL · {request.method} {request.url.path}",
        attachment_type=allure.attachment_type.TEXT,
    )


def attach_response(response: Response) -> None:
    request = response.request
    status = f"{response.http_version} {response.status_code} {response.reason_phrase}"
    headers = "\n".join(
        f"{name}: {value}" for name, value in report_headers(response.headers)
    )
    body = format_body(response.read(), indent=2)
    allure.attach(
        f"{status}\n{headers}\n\n{body}",
        name=f"Response · HTTP · {request.method} {request.url.path} · {response.status_code}",
        attachment_type=allure.attachment_type.TEXT,
    )
