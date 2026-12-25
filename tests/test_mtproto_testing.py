import asyncio
import logging
import unittest
from unittest.mock import AsyncMock, Mock, patch

from src import mtproto_testing


class ParseMtprotoProxyTest(unittest.TestCase):
    def test_parses_telegram_and_tg_links(self):
        expected = ("1.1.1.1", 443, "abcd")

        self.assertEqual(
            mtproto_testing.parse_mtproto_proxy(
                "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd"
            ),
            expected,
        )
        self.assertEqual(
            mtproto_testing.parse_mtproto_proxy(
                "tg://proxy?server=1.1.1.1&port=443&secret=abcd"
            ),
            expected,
        )

    def test_rejects_invalid_port(self):
        with self.assertRaises(ValueError):
            mtproto_testing.parse_mtproto_proxy(
                "https://t.me/proxy?server=1.1.1.1&port=70000&secret=abcd"
            )


class TestMtprotoProxyTest(unittest.IsolatedAsyncioTestCase):
    @patch("src.mtproto_testing.TelegramClient")
    async def test_connects_and_disconnects(self, telegram_client):
        client = AsyncMock()
        telegram_client.return_value = client
        client.connect = AsyncMock()
        client.disconnect = AsyncMock()
        client.is_connected = Mock(return_value=True)

        result = await mtproto_testing.test_mtproto_proxy(
            "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd",
            12345,
            "api-hash",
        )

        self.assertIsNotNone(result)
        self.assertGreaterEqual(result, 0)
        client.connect.assert_awaited_once()
        client.assert_awaited_once()
        client.disconnect.assert_awaited_once()

    @patch("src.mtproto_testing.TelegramClient")
    async def test_disconnects_after_timeout(self, telegram_client):
        client = AsyncMock()
        telegram_client.return_value = client
        client.connect = AsyncMock(side_effect=TimeoutError)
        client.disconnect = AsyncMock()

        with self.assertRaises(TimeoutError):
            await mtproto_testing.test_mtproto_proxy(
                "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd",
                12345,
                "api-hash",
            )

        client.disconnect.assert_awaited_once()

    async def test_tests_proxies_concurrently_and_preserves_order(self):
        active = 0
        max_active = 0

        async def test_proxy(proxy_link, _api_id, _api_hash):
            nonlocal active, max_active
            active += 1
            max_active = max(max_active, active)
            await asyncio.sleep(0.01)
            active -= 1
            return int(proxy_link)

        with patch("src.mtproto_testing.test_mtproto_proxy", side_effect=test_proxy):
            results = await mtproto_testing.test_mtproto_proxies(
                ["1", "2", "3"], 12345, "api-hash", workers=2
            )

        self.assertEqual(max_active, 2)
        self.assertEqual(
            results,
            [("working", 1), ("working", 2), ("working", 3)],
        )

    async def test_reports_invalid_proxy_and_continues(self):
        async def test_proxy(proxy_link, _api_id, _api_hash):
            if proxy_link == "invalid":
                raise mtproto_testing.InvalidMtprotoProxyError("invalid")
            return 25

        with patch("src.mtproto_testing.test_mtproto_proxy", side_effect=test_proxy):
            results = await mtproto_testing.test_mtproto_proxies(
                ["invalid", "valid"], 12345, "api-hash", workers=2
            )

        self.assertEqual(results, [("invalid proxy", None), ("working", 25)])

    async def test_reports_progress_and_suppresses_telethon_logs(self):
        telethon_logger = logging.getLogger("telethon")
        original_log_level = telethon_logger.level
        progress = []

        async def test_proxy(proxy_link, _api_id, _api_hash):
            self.assertEqual(telethon_logger.level, logging.CRITICAL + 1)
            if proxy_link == "broken":
                raise ConnectionError("connection refused")
            return 25

        with patch("src.mtproto_testing.test_mtproto_proxy", side_effect=test_proxy):
            results = await mtproto_testing.test_mtproto_proxies(
                ["broken", "working"],
                12345,
                "api-hash",
                workers=1,
                progress_callback=lambda *entry: progress.append(entry),
            )

        self.assertEqual(telethon_logger.level, original_log_level)
        self.assertCountEqual(
            results, [("connection failed", None), ("working", 25)]
        )
        self.assertCountEqual(
            progress,
            [(1, 2, "connection failed", None), (2, 2, "working", 25)],
        )


class GetWorkingProxyLinksTest(unittest.TestCase):
    def test_returns_working_proxies_sorted_by_ping(self):
        proxy_links = ["slow", "timeout", "fast", "tie", "invalid"]
        results = [
            ("working", 50),
            ("timeout", None),
            ("working", 10),
            ("working", 10),
            ("invalid proxy", None),
        ]

        self.assertEqual(
            mtproto_testing.get_working_proxy_links(proxy_links, results),
            ["fast", "tie", "slow"],
        )
