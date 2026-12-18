import re

V2RAY_PATTERN = r"^(vmess|vless|ss|trojan|hysteria|hysteria|hy2)://.+(?=\n)?"
MTPROTO_PATTERN = (
    r"(?<![\w])(?:"
    r"https?://(?:t\.me|telegram\.me)/proxy\?[^\s<>\[\]{}\"'()]+"
    r"|tg://proxy\?[^\s<>\[\]{}\"'()]+"
    r")"
)
SLIPNET_PATTERN = r"^(slipnet|slipnet-enc)://.+(?=\n)?"


def _clean_mtproto_link(link):
    return link.rstrip(".,;!?")


def _is_mtproto_link(link):
    if not isinstance(link, str):
        return False

    link = _clean_mtproto_link(link)
    return re.search(
        r"^(?:https?://(?:t\.me|telegram\.me)/proxy\?|tg://proxy\?)",
        link,
        re.I,
    ) is not None


def extract_multiple_scheme_proxies(result_text, is_v2ray = True):
    regex_pattern = None

    if is_v2ray:
        regex_pattern = V2RAY_PATTERN
    else:
        regex_pattern = SLIPNET_PATTERN

    proxies_list = [
        match.group() for match in re.finditer(regex_pattern, result_text, re.M)
    ]
    proxies_string = "\n".join(proxies_list)

    return proxies_string


def extract_mtproto_proxies(result_text, message_entities=None):
    proxies_list = []
    seen = set()

    for match in re.findall(MTPROTO_PATTERN, result_text, re.I):
        link = _clean_mtproto_link(match)
        if link not in seen:
            seen.add(link)
            proxies_list.append(link)

    for entity in message_entities or []:
        link = getattr(entity, "url", None)
        if link is None and isinstance(entity, str):
            link = entity

        if _is_mtproto_link(link):
            link = _clean_mtproto_link(link)
            if link not in seen:
                seen.add(link)
                proxies_list.append(link)

    return "\n".join(proxies_list)

