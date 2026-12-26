"""Link Inspector: checks every link WITHOUT opening it (pure static analysis, no network)."""
import re, unicodedata
from urllib.parse import urlparse
from app.state import ScamState

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"')]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|ng|co|info|xyz|top|click|link|online|site|live|shop|app|io|me|ly)(?:/[^\s]*)?", re.I)
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "is.gd", "rb.gy", "shorturl.at", "tiny.cc", "ow.ly", "s.id"}
RISKY_TLDS = {"xyz", "top", "click", "link", "online", "site", "live", "shop", "info"}
BRANDS = {"paypal": "paypal.com", "amazon": "amazon.com", "apple": "apple.com", "netflix": "netflix.com",
          "gtbank": "gtbank.com", "accessbank": "accessbankplc.com", "firstbank": "firstbanknigeria.com",
          "zenith": "zenithbank.com", "opay": "opayweb.com", "dhl": "dhl.com", "fedex": "fedex.com",
          "whatsapp": "whatsapp.com", "binance": "binance.com", "microsoft": "microsoft.com", "google": "google.com"}
LOOKALIKE = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "4": "a", "7": "t", "$": "s", "@": "a"})


def inspect(url: str) -> dict:
    raw = url if url.lower().startswith(("http://", "https://")) else "http://" + url
    p = urlparse(raw)
    host = (p.hostname or "").lower()
    flags = []
    if url.lower().startswith("http://"):
        flags.append("Not encrypted (http, not https)")
    if host.startswith("xn--") or ".xn--" in host or any(ord(c) > 127 for c in host):
        flags.append("Uses look-alike foreign characters in the address (punycode)")
    if host in SHORTENERS:
        flags.append("Shortened link hides where it really goes")
    if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host):
        flags.append("Raw IP address instead of a company website")
    tld = host.rsplit(".", 1)[-1] if "." in host else ""
    if tld in RISKY_TLDS:
        flags.append(f"Cheap domain ending '.{tld}' often used by scammers")
    if host.count("-") >= 2 or host.count(".") >= 4:
        flags.append("Unusually long or hyphenated address")
    norm = host.translate(LOOKALIKE)
    for brand, real in BRANDS.items():
        if brand in norm and not (host == real or host.endswith("." + real)):
            what = "pretends to be" if brand in host else "spells a look-alike of"
            flags.append(f"Address {what} {brand.title()} but isn't the real {real}")
            break
    return {"url": url, "host": host, "flags": flags, "risky": bool(flags)}


def link_inspector(state: ScamState) -> ScamState:
    urls = list(dict.fromkeys(m.group(0).rstrip(".,!") for m in URL_RE.finditer(state["message"])))
    links = [inspect(u) for u in urls]
    log = list(state.get("log", []))
    log.append(f"[link-inspector] {len(links)} link(s) checked without opening; {sum(l['risky'] for l in links)} risky")
    return {**state, "links": links, "log": log}
