import asyncio
from urllib.parse import parse_qs, urlparse

from telethon import TelegramClient, connection


def parse_mtproto_proxy(proxy_link):
    parsed_url = urlparse(proxy_link)
    valid_url = (
        parsed_url.scheme in ("http", "https")
        and parsed_url.netloc.lower() in ("t.me", "telegram.me")
        and parsed_url.path == "/proxy"
    ) or (
        parsed_url.scheme == "tg"
        and parsed_url.netloc.lower() == "proxy"
    )

    if not valid_url:
        raise ValueError("Invalid MTProto proxy link")

    query = parse_qs(parsed_url.query)
    try:
        server = query["server"][0]
        port = int(query["port"][0])
        secret = query["secret"][0]
    except (KeyError, IndexError, ValueError) as error:
        raise ValueError("Invalid MTProto proxy link") from error

    if not server or not secret or not 1 <= port <= 65535:
        raise ValueError("Invalid MTProto proxy link")

    return server, port, secret


async def test_mtproto_proxy(proxy_link, api_id, api_hash, timeout=10):
    proxy = parse_mtproto_proxy(proxy_link)
    client = TelegramClient(
        None,
        api_id,
        api_hash,
        proxy=proxy,
        connection=connection.ConnectionTcpMTProxyRandomizedIntermediate,
    )

    try:
        await asyncio.wait_for(client.connect(), timeout=timeout)
        return client.is_connected()
    finally:
        await client.disconnect()
