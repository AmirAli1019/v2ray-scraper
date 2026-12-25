<p align="center">
  <a href="README-fa.md">فارسی</a>
</p>

# v2ray scraper

This Python script connects to multiple Telegram channels and groups and extracts proxy configurations from recent messages, including **V2Ray** and **MTProto** links.

---

## 🚀 Installation

Fisrt, clone the repository:

```bash
git clone https://github.com/AmirAli1019/v2ray-scraper
```

Install the required dependencies:

```bash
pip install telethon

# optional (for clipboard support)
pip install pyperclip

# optional (for HTTP, SOCKS4, and SOCKS5 proxy support; not needed for MTProto proxies)
pip install PySocks
```

The dependency versions pinned in `requirements.txt` are the latest releases currently published on PyPI:

```
Telethon 1.46.0
PySocks 1.7.1
pyperclip 1.11.0
```

The PyPI project is still named **PySocks**. Package names are case-insensitive to `pip`, so `pysocks` also installs the same package.

To install all dependencies at the pinned versions:

```
pip install -r requirements.txt
```

## ▶️ Usage

Run the script:

```bash
python src/v2ray-scraper.py [options]
```

After you run the program for the first time. It asks you for your telegram account phone number and other login requirements.
Actually it uses your telegram account to access channels so you can add a private channel or a private group to `channels.json` file. Edit this file according to the configuration guide below.

For scraping data from private channels and groups ensure that you have joined them in telegram.

**Warning: After logging in, a file with the extension `.session` will be created. this is the key to access your telegram account so you don't need to login every time you run the program, but notice that you must keep the `.session` file in a safe place to prevent others to access your telegram account**

## ⚙️ Configuration

The configuration file is channels.json.

- It contains:

  - A list of Telegram channels.

  - api_id and api_hash (needed for Telegram API authentication).

  - For each channel, you can specify how many recent messages to fetch.

By default, the script uses Telegram Desktop API keys, so you can run it without changes.
However, you may replace them with your own api_id and api_hash if needed.

## Command Line Options

|option|description|
|------|------|
|`-v,--v2ray`|Extract v2ray proxies|
|`-l,--slipnet`|Extract SlipNet proxies|
|`-m,--mtproto`|Extract mtproto proxies|
|`--test-mtproto`|Test extracted MTProto proxies by connecting to Telegram (implies `--mtproto`)|
|`--mtproto-test-workers <count>`|Maximum number of concurrent MTProto tests (default: 10)|
|`-s,--session`|The name of the session file (default: session_name.session)|
|`-n,--no-save-messages`|Do not save the full messages of proxy channels to a file|
|`-f,--messages-file`|The name of the file to save channels messages (default: channels_messages.txt)|
|`-c,--auto-copy`|Automatically copy extracted proxies to clipboard|
|`-e,--save-extracted`|Save the extracted proxies in a file|
|`-p,--print-proxies`|Print the extracted proxy configurations to the console|
|`-d,--disable-delay`|disables the delays between connections to different telegram channels (not recommended!)|
|`-r, --retries`|Set the number of retries when the connection to the telegram server is lost. (default: infinite).|
|`--proxy`|Specify a proxy in the form: scheme://host:port. Supported: HTTP, SOCKS4 and SOCKS5, MTProto|
|`--delay`|Specify the random delay interval in seconds in the format \<min\>-\<max\>. (default: 1.0-1.6)|
|`-h,--help`|Show the help message and exit|

For `--proxy` argument the given MTProto proxy must be like this: `https://t.me/proxy?server=...&port=...&secret=...` or `tg://proxy?server=...&port=...&secret=...`

**note: Always remember to put the MTProto link in a pair of quotation characters like this:
`--proxy "https://t.me/proxy?server=...&port=...&secret=..."`
Maybe your shell consider some of chracters in the MTProto link as codes and causes unexcepted outputs.**

## Termux Support

You can use `v2ray-scraper` on android using Termux. First download it from [f-droid](https://f-droid.org/packages/com.termux/).
Then clone the repo and install python3:

```bash
apt update && apt upgrade -y
pkg install git python3
git clone https://github.com/amirali1019/v2ray-scraper
```

Next, install `telethon`:

```bash
pip install telethon

# optional (for HTTP, SOCKS4, and SOCKS5 proxy support; not needed for MTProto proxies)
pip install PySocks
```

But if you want clipboard support you cannot use `pyperclip` for that. Instead install [Termux:API](https://f-droid.org/packages/com.termux.api/) from F-Droid and the package `termux-api` on termux:

```bash
pkg install termux-api
```

Then you can run it on your mobile in the same way you run it on your computer.

## 📋 Example

```bash
# Extract V2Ray proxies, copy them to clipboard, and print to console
python src/v2ray-scraper.py -v -c -p
```

### Test extracted MTProto proxies

`--test-mtproto` also enables MTProto extraction and checks the Telegram API
through each extracted proxy, reporting the round-trip latency of a Telegram
request. Tests run concurrently (10 at a time by default); use
`--mtproto-test-workers <count>` to adjust the limit. Each test has a 10-second
timeout. A colored progress result is printed as each proxy test completes,
without displaying proxy links; failures are labeled as timeouts, invalid links,
connection failures, or a sanitized error type. Telethon's internal test logs
are suppressed so the scraper can report the result clearly. When `-c` is used
with `--test-mtproto`, only working MTProto proxies are copied to the clipboard,
automatically sorted by ascending ping. Printed and saved lists keep their
original extraction order.
Printed and saved extracted lists still include all proxies. Without
`--test-mtproto`, `-c` copies all extracted proxies. Use `-p` to print the
extracted links or `-e <file_name>` to save them.

```bash
python src/v2ray-scraper.py --test-mtproto -p
```

## ⚠️ Disclaimer

I do not support any use of this tool for censorship, surveillance, or any form of human rights violation.

By using this code, you agree to take full responsibility for how it is used.

## Credits / Attribution

This project was originally inspired by a small script which was published on Telegram with no specified license.
This repository include some portions from the first version with many modifications and new feature.

The link of first version on Telegram (may be unavailable in future): [Telegram source](https://t.me/SoniaNotes/1015)

If the original author identifies themselves and requests changes, I will fully comply.
