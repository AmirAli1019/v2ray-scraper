import unittest
from unittest.mock import AsyncMock, patch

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
        client = telegram_client.return_value
        client.connect = AsyncMock()
        client.disconnect = AsyncMock()
        client.is_connected.return_value = True

        result = await mtproto_testing.test_mtproto_proxy(
            "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd",
            12345,
            "api-hash",
        )

        self.assertTrue(result)
        client.connect.assert_awaited_once()
        client.disconnect.assert_awaited_once()
