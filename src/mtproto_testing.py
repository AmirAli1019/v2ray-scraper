import asyncio
import logging
import time
from urllib.parse import parse_qs, urlparse

from telethon import TelegramClient, connection
from telethon.tl.functions.help import GetConfigRequest


class InvalidMtprotoProxyError(ValueError):
    pass


def parse_mtproto_proxy(proxy_link):
    try:
        parsed_url = urlparse(proxy_link)
    except ValueError as error:
        raise InvalidMtprotoProxyError("Invalid MTProto proxy link") from error
    valid_url = (
        parsed_url.scheme in ("http", "https")
        and parsed_url.netloc.lower() in ("t.me", "telegram.me")
        and parsed_url.path == "/proxy"
    ) or (
        parsed_url.scheme == "tg"
        and parsed_url.netloc.lower() == "proxy"
    )

    if not valid_url:
        raise InvalidMtprotoProxyError("Invalid MTProto proxy link")

    query = parse_qs(parsed_url.query)
    try:
        server = query["server"][0]
        port = int(query["port"][0])
        secret = query["secret"][0]
    except (KeyError, IndexError, ValueError) as error:
        raise InvalidMtprotoProxyError("Invalid MTProto proxy link") from error

    if not server or not secret or not 1 <= port <= 65535:
        raise InvalidMtprotoProxyError("Invalid MTProto proxy link")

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

    async def connect_and_check():
        await client.connect()
        if not client.is_connected():
            return None

        started = time.perf_counter()
        await client(GetConfigRequest())
        return (time.perf_counter() - started) * 1000

    try:
        return await asyncio.wait_for(connect_and_check(), timeout=timeout)
    finally:
        await asyncio.wait_for(client.disconnect(), timeout=2)


async def test_mtproto_proxies(
    proxy_links, api_id, api_hash, workers=10, progress_callback=None
):
    semaphore = asyncio.Semaphore(workers)
    completed = 0

    async def test_one(proxy_link):
        nonlocal completed
        async with semaphore:
            try:
                latency_ms = await test_mtproto_proxy(
                    proxy_link, api_id, api_hash
                )
                result = (
                    ("working", latency_ms)
                    if latency_ms is not None
                    else ("unreachable", None)
                )
            except asyncio.TimeoutError:
                result = "timeout", None
            except InvalidMtprotoProxyError:
                result = "invalid proxy", None
            except (ConnectionError, OSError):
                result = "connection failed", None
            except Exception as error:
                result = f"failed ({type(error).__name__})", None

            completed += 1
            if progress_callback is not None:
                progress_callback(completed, len(proxy_links), *result)
            return result

    telethon_logger = logging.getLogger("telethon")
    original_log_level = telethon_logger.level
    telethon_logger.setLevel(logging.CRITICAL + 1)
    try:
        return await asyncio.gather(*(test_one(link) for link in proxy_links))
    finally:
        telethon_logger.setLevel(original_log_level)


def get_working_proxy_links(proxy_links, results):
    working_proxies = [
        (proxy_link, latency_ms)
        for proxy_link, (status, latency_ms) in zip(proxy_links, results)
        if status == "working"
    ]
    working_proxies.sort(key=lambda proxy: proxy[1])
    return [proxy_link for proxy_link, _ in working_proxies]
