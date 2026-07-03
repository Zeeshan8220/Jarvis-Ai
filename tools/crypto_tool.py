import requests
from config import USER_NAME, NEWS_API_KEY

_BASE = "https://api.coingecko.com/api/v3"
_HEADERS = {"Accept": "application/json"}

_COIN_MAP = {
    "bitcoin": "bitcoin",   "btc": "bitcoin",
    "ethereum": "ethereum", "eth": "ethereum",
    "solana": "solana",     "sol": "solana",
    "dogecoin": "dogecoin", "doge": "dogecoin",
    "cardano": "cardano",   "ada": "cardano",
    "binancecoin": "binancecoin", "bnb": "binancecoin",
    "ripple": "ripple",     "xrp": "ripple",
    "litecoin": "litecoin", "ltc": "litecoin",
    "shiba inu": "shiba-inu", "shib": "shiba-inu",
    "polygon": "matic-network", "matic": "matic-network",
    "polkadot": "polkadot", "dot": "polkadot",
    "chainlink": "chainlink", "link": "chainlink",
    "tether": "tether",     "usdt": "tether",
    "tron": "tron",         "trx": "tron",
}


def _coin_id(name: str) -> str:
    return _COIN_MAP.get(name.lower().strip(), name.lower().strip())


def _fmt_usd(n) -> str:
    return f"${n:,.2f}"


def _fmt_pkr(n) -> str:
    return f"PKR {n:,.0f}"


def get_crypto_price(coin: str) -> str:
    cid = _coin_id(coin)
    try:
        r = requests.get(
            f"{_BASE}/simple/price",
            params={"ids": cid, "vs_currencies": "usd,pkr", "include_24hr_change": "true"},
            headers=_HEADERS, timeout=8
        )
        data = r.json().get(cid, {})
        if not data:
            return f"Could not find data for {coin}, {USER_NAME}."
        usd    = data.get("usd", 0)
        pkr    = data.get("pkr", 0)
        change = data.get("usd_24h_change", 0)
        sign   = "+" if change >= 0 else ""
        return (
            f"{coin.title()} is currently {_fmt_usd(usd)} "
            f"({_fmt_pkr(pkr)}). "
            f"24h change: {sign}{change:.2f}%, {USER_NAME}."
        )
    except Exception as e:
        return f"Could not fetch {coin} price, {USER_NAME}. {e}"


def get_crypto_info(coin: str) -> str:
    cid = _coin_id(coin)
    try:
        r = requests.get(
            f"{_BASE}/coins/{cid}",
            params={"localization": "false", "tickers": "false", "community_data": "false"},
            headers=_HEADERS, timeout=10
        )
        d    = r.json()
        mkt  = d.get("market_data", {})
        name = d.get("name", coin.title())
        rank = d.get("market_cap_rank", "N/A")
        price_usd = mkt.get("current_price", {}).get("usd", 0)
        price_pkr = mkt.get("current_price", {}).get("pkr", 0)
        change_24 = mkt.get("price_change_percentage_24h", 0)
        high_24   = mkt.get("high_24h", {}).get("usd", 0)
        low_24    = mkt.get("low_24h",  {}).get("usd", 0)
        ath       = mkt.get("ath",      {}).get("usd", 0)
        mcap      = mkt.get("market_cap", {}).get("usd", 0)
        supply    = mkt.get("circulating_supply", 0)
        sign      = "+" if change_24 >= 0 else ""
        return (
            f"{name} (Rank #{rank}) — "
            f"Price: {_fmt_usd(price_usd)} ({_fmt_pkr(price_pkr)}) | "
            f"24h: {sign}{change_24:.2f}% | "
            f"High: {_fmt_usd(high_24)} | Low: {_fmt_usd(low_24)} | "
            f"ATH: {_fmt_usd(ath)} | "
            f"Market Cap: {_fmt_usd(mcap)} | "
            f"Supply: {supply:,.0f}, {USER_NAME}."
        )
    except Exception as e:
        return f"Could not fetch info for {coin}, {USER_NAME}. {e}"


def get_top_cryptos(limit: int = 10) -> str:
    try:
        r = requests.get(
            f"{_BASE}/coins/markets",
            params={
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": limit,
                "page": 1,
                "sparkline": "false",
                "price_change_percentage": "24h",
            },
            headers=_HEADERS, timeout=10
        )
        coins = r.json()
        lines = [f"Top {limit} Cryptocurrencies by Market Cap, {USER_NAME}:\n"]
        for i, c in enumerate(coins, 1):
            chg  = c.get("price_change_percentage_24h", 0) or 0
            sign = "+" if chg >= 0 else ""
            lines.append(
                f"{i:>2}. {c['name']:<14} {_fmt_usd(c['current_price']):<14} {sign}{chg:.2f}%"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Could not fetch top cryptos, {USER_NAME}. {e}"


def get_crypto_news(coin: str) -> str:
    if not NEWS_API_KEY:
        return f"NewsAPI key not set, {USER_NAME}. Please add it to .env."
    try:
        r = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": f"{coin} cryptocurrency",
                "sortBy": "publishedAt",
                "pageSize": 5,
                "language": "en",
                "apiKey": NEWS_API_KEY,
            },
            timeout=8
        )
        articles = r.json().get("articles", [])
        if not articles:
            return f"No recent news found for {coin}, {USER_NAME}."
        lines = [f"Latest {coin.title()} news, {USER_NAME}:\n"]
        for i, a in enumerate(articles, 1):
            lines.append(f"{i}. {a['title']} — {a.get('source', {}).get('name', '')}")
        return "\n".join(lines)
    except Exception as e:
        return f"Could not fetch news, {USER_NAME}. {e}"


def get_portfolio_value(holdings: dict) -> str:
    try:
        ids = [_coin_id(c) for c in holdings]
        r   = requests.get(
            f"{_BASE}/simple/price",
            params={"ids": ",".join(ids), "vs_currencies": "usd,pkr"},
            headers=_HEADERS, timeout=8
        )
        prices   = r.json()
        lines    = [f"Portfolio Summary, {USER_NAME}:\n"]
        total_usd = total_pkr = 0.0
        for coin, amount in holdings.items():
            cid   = _coin_id(coin)
            p_usd = prices.get(cid, {}).get("usd", 0)
            p_pkr = prices.get(cid, {}).get("pkr", 0)
            val_u = p_usd * float(amount)
            val_p = p_pkr * float(amount)
            total_usd += val_u
            total_pkr += val_p
            lines.append(
                f"  {coin.title()}: {amount} × {_fmt_usd(p_usd)} = {_fmt_usd(val_u)}"
            )
        lines.append(f"\nTotal: {_fmt_usd(total_usd)} ({_fmt_pkr(total_pkr)})")
        return "\n".join(lines)
    except Exception as e:
        return f"Could not calculate portfolio, {USER_NAME}. {e}"
