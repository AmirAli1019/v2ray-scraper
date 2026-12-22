"""
MIT License

Copyright (c) 2025-2026 Amir Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

**Attribution Notice**

This project includes portions of code originally published without a license
by an unknown author on Telegram. These parts have been modified and extended
with many new features.

First version resource (maybe unavailable in future): https://t.me/SoniaNotes/1015

If the original author identifies themselves and requests removal or attribution
adjustment, I will fully cooperate to make the necessary changes.
"""

__version__ = "1.7.0"

from cli import cli_args

from telethon.sync import TelegramClient, connection
from telethon.tl.functions.messages import GetHistoryRequest
from telethon.errors import ChannelPrivateError, PeerIdInvalidError

import asyncio
import extractors
import json
import os
import random
import sys
import mtproto_testing

proxy_argument_parsing = None

if cli_args.args.proxy:
    from cli import proxy_argument_parsing

# --- checking for auto copy option enabled and the platform working on ---


def set_copy_function():
    if os.name == "posix":
        if cli_args.is_termux():
            return cli_args.termux_copy

    return __import__("pyperclip").copy


if cli_args.args.auto_copy:
    copy_function = set_copy_function()


def colorize(text, color):
    colors = {"cyan": "36", "green": "32", "red": "31", "yellow": "33"}
    if "NO_COLOR" in os.environ or not sys.stdout.isatty():
        return text
    return f"\033[{colors[color]}m{text}\033[0m"


def mtproto_status_color(status):
    if status == "working":
        return "green"
    if status == "invalid proxy":
        return "yellow"
    return "red"


session_name = cli_args.args.session

# --- loads channels list and API keys ---

channels_path = os.path.join(os.path.dirname(__file__), "channels.json")
with open(channels_path) as f:
    channels, api = json.load(f)

# --- shuffles the channels list randomly ---

channels = list(channels.items())
random.shuffle(channels)
channels = dict(channels)

# ----------------------------


def handle_proxies_output(
    result_text,
    mtproto_links=None,
    mtproto_proxies=None,
    clipboard_mtproto_proxies=None,
):
    if not cli_args.args.no_save_messages:
        with open(cli_args.args.messages_file, "w", encoding="utf-8") as f:
            f.write(result_text)

        print(f"\nAll messages have been saved to {cli_args.args.messages_file!r}.")

    proxies = ""
    clipboard_proxies = ""
    if cli_args.args.v2ray:
        v2ray_proxies = extractors.extract_multiple_scheme_proxies(result_text) + "\n\n"
        proxies += v2ray_proxies
        clipboard_proxies += v2ray_proxies

    if cli_args.args.slipnet:
        slipnet_proxies = (
            extractors.extract_multiple_scheme_proxies(result_text, False) + "\n\n"
        )
        proxies += slipnet_proxies
        clipboard_proxies += slipnet_proxies

    if cli_args.args.mtproto or cli_args.args.test_mtproto:
        if mtproto_proxies is None:
            mtproto_proxies = extractors.extract_mtproto_proxies(
                result_text, mtproto_links
            )
        proxies += mtproto_proxies
        clipboard_proxies += (
            mtproto_proxies
            if clipboard_mtproto_proxies is None
            else clipboard_mtproto_proxies
        )

    if cli_args.args.auto_copy:
        copy_function(clipboard_proxies)

        print("Selected proxy configs have been copied to clipboard")

    if cli_args.args.save_extracted:
        with open(cli_args.args.save_extracted, "w", encoding="utf-8") as f:
            f.write(proxies)

        print(
            f"All extracted proxy configs have been save to {cli_args.args.save_extracted!r}"
        )

    if cli_args.args.print_proxies:
        print(proxies)


# --- the main program ---


async def main():
    channel_number = 1
    result_text = ""
    mtproto_links = []
    for channel_identifier in channels:
        try:
            if not cli_args.args.disable_delay:
                await asyncio.sleep(random.uniform(*delay_interval))

            print(
                f"{channel_number}. Attempting to connect to channel: {channel_identifier} ..."
            )
            channel = await client.get_entity(channel_identifier)

            history = await client(
                GetHistoryRequest(
                    peer=channel,
                    limit=channels[channel_identifier],
                    offset_date=None,
                    offset_id=0,
                    max_id=0,
                    min_id=0,
                    add_offset=0,
                    hash=0,
                )
            )

            messages = history.messages

            result_text += (
                f"\n\n--- Channel: {channel.title} ({channel_identifier}) ---\n"
            )
            print(f"Reading messages from '{channel.title}'...")

            message_count = 0
            for msg in messages:
                if msg.message:
                    result_text += msg.message + "\n"
                    message_count += 1

                for entity in getattr(msg, "entities", None) or []:
                    link = getattr(entity, "url", None)
                    if link:
                        mtproto_links.append(link)

            if message_count == 0:
                result_text += "No text messages were found in this channel.\n"

        except (ChannelPrivateError, PeerIdInvalidError):
            error_msg = f"Error: Channel '{channel_identifier}' is private or could not be found. Please ensure you are a member or the username is correct."
            print(error_msg)
            result_text += f"\n\n--- Channel: {channel_identifier} ---\n{error_msg}\n"

        except Exception as e:
            error_msg = f"An unexpected error occurred for '{channel_identifier}': {type(e).__name__} - {e}"
            print(error_msg)
            result_text += f"\n\n--- Channel: {channel_identifier} ---\n{error_msg}\n"

        finally:
            channel_number += 1

    mtproto_proxies = extractors.extract_mtproto_proxies(result_text, mtproto_links)
    clipboard_mtproto_proxies = None
    if cli_args.args.test_mtproto:
        proxy_links = mtproto_proxies.splitlines()
        if not proxy_links:
            print(colorize("No MTProto proxies found to test.", "yellow"))

        if proxy_links:
            concurrency = min(cli_args.args.mtproto_test_workers, len(proxy_links))
            print(
                colorize(
                    f"Testing {len(proxy_links)} MTProto proxies "
                    f"({concurrency} concurrent)...",
                    "cyan",
                )
            )

            def report_test_progress(completed, total, status, latency_ms):
                progress = f"[{completed}/{total}] {status}"
                if latency_ms is not None:
                    progress += f" ({latency_ms:.0f} ms)"
                print(f"  {colorize(progress, mtproto_status_color(status))}")

            results = await mtproto_testing.test_mtproto_proxies(
                proxy_links,
                api["api_id"],
                api["api_hash"],
                workers=concurrency,
                progress_callback=report_test_progress,
            )
            clipboard_mtproto_proxies = "\n".join(
                mtproto_testing.get_working_proxy_links(proxy_links, results)
            )
            counts = {}
            for status, _ in results:
                counts[status] = counts.get(status, 0) + 1
            summary = ", ".join(
                f"{count} {colorize(status, mtproto_status_color(status))}"
                for status, count in sorted(counts.items())
            )
            print(f"Test summary: {summary}.")

    handle_proxies_output(
        result_text,
        mtproto_links,
        mtproto_proxies,
        clipboard_mtproto_proxies,
    )


try:
    # ----- determining the connection type according to the type of proxy -----
    connection_type = connection.ConnectionTcpFull

    if cli_args.args.proxy:
        if proxy_argument_parsing.is_mtproto(cli_args.args.proxy):
            connection_type = connection.ConnectionTcpMTProxyRandomizedIntermediate

    # ----- determining the proxy -----

    if cli_args.args.proxy:
        proxy = proxy_argument_parsing.get_proxy_components(cli_args.args.proxy)

    else:
        proxy = None

    # ----- starting the program -----

    delay_interval = cli_args.set_delay_interval(cli_args.args.delay)

    with TelegramClient(
        session_name,
        api["api_id"],
        api["api_hash"],
        connection_retries=cli_args.args.retries,
        proxy=proxy,
        connection=connection_type,
    ) as client:
        client.loop.run_until_complete(main())
except ConnectionError as error_msg:
    print(error_msg)
