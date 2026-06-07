import re

V2RAY_PATTERN = r"^(vmess|vless|ss|trojan|hysteria|hysteria|hy2)://.+(?=\n)?"
MTPROTO_PATTERN = r"^https://t\.me/proxy\?server=.+(?=\n)?"
SLIPNET_PATTERN = r"^(slipnet|slipnet-enc)://.+(?=\n)?"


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


def extract_mtproto_proxies(result_text):
    proxies_list = re.findall(MTPROTO_PATTERN, result_text, re.M)
    proxies_string = "\n".join(proxies_list)

    return proxies_string

