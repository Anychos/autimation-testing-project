from httpx import Client

from src.api.config import settings
from tools.allure_http import attach_request, attach_response


def public_client_builder() -> Client:
    return Client(
        base_url=settings.http_client.url,
        timeout=settings.http_client.timeout,
        headers={"Origin": settings.http_client.url},
        event_hooks={"request": [attach_request], "response": [attach_response]},
    )
