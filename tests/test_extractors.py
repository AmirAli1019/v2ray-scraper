import unittest

from src import extractors


class Entity:
    def __init__(self, url=None):
        self.url = url


class ExtractMtprotoProxiesTest(unittest.TestCase):
    def test_extracts_plain_text_link(self):
        text = (
            "Proxy:\n"
            "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd"
        )

        result = extractors.extract_mtproto_proxies(text)

        self.assertEqual(
            result,
            "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd",
        )

    def test_extracts_telegram_text_url_entity(self):
        text = "Open the MTProto proxy"
        entities = [Entity("tg://proxy?server=1.1.1.1&port=443&secret=abcd")]

        result = extractors.extract_mtproto_proxies(text, entities)

        self.assertEqual(
            result,
            "tg://proxy?server=1.1.1.1&port=443&secret=abcd",
        )

    def test_deduplicates_text_and_entity_links(self):
        link = "https://t.me/proxy?server=1.1.1.1&port=443&secret=abcd"

        result = extractors.extract_mtproto_proxies(link, [Entity(link)])

        self.assertEqual(result, link)

    def test_extracts_multiple_plain_text_domains(self):
        text = (
            "https://telegram.me/proxy?server=1.1.1.1&port=443&secret=one\n"
            "https://t.me/proxy?server=2.2.2.2&port=443&secret=two"
        )

        result = extractors.extract_mtproto_proxies(text)

        self.assertEqual(
            result,
            "https://telegram.me/proxy?server=1.1.1.1&port=443&secret=one\n"
            "https://t.me/proxy?server=2.2.2.2&port=443&secret=two",
        )


if __name__ == "__main__":
    unittest.main()
