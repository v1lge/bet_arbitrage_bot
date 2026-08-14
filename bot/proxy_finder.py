"""Автоматический поиск бесплатных прокси для доступа к Telegram API."""

import asyncio
import logging
from typing import Optional

import aiohttp
import ssl

logger = logging.getLogger(__name__)

# Публичные источники списков бесплатных прокси
PROXY_SOURCES = [
    # HTTP прокси
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
    # SOCKS5 прокси
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=10000&country=all",
    # SOCKS4 прокси
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
]

# Хост для проверки прокси (Telegram API)
TELEGRAM_API_HOST = "api.telegram.org"

# Таймауты
FETCH_TIMEOUT = 10
CHECK_TIMEOUT = 5
MAX_PROXIES_TO_CHECK = 50


async def _fetch_proxy_list(session: aiohttp.ClientSession, url: str) -> list[str]:
    """Скачать список прокси с источника."""
    try:
        async with session.get(url, timeout=FETCH_TIMEOUT) as resp:
            if resp.status != 200:
                return []
            text = await resp.text()
            proxies = []
            for line in text.splitlines():
                line = line.strip()
                if line and ":" in line and not line.startswith("#"):
                    proxies.append(line)
            return proxies
    except Exception as e:
        logger.warning(f"Не удалось получить прокси с {url}: {e}")
        return []


async def _check_proxy(proxy: str, proxy_type: str) -> bool:
    """Проверить, работает ли прокси для доступа к Telegram API."""
    proxy_url = f"{proxy_type}://{proxy}"
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        if proxy_type in ("socks4", "socks5"):
            from aiohttp_socks import ProxyConnector

            connector = ProxyConnector.from_url(proxy_url, ssl=ctx)
            async with aiohttp.ClientSession(connector=connector) as socks_session:
                async with socks_session.get(
                    f"https://{TELEGRAM_API_HOST}/",
                    timeout=CHECK_TIMEOUT,
                ) as resp:
                    return resp.status < 500
        else:
            # HTTP прокси
            connector = aiohttp.TCPConnector(ssl=ctx)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.get(
                    f"https://{TELEGRAM_API_HOST}/",
                    proxy=proxy_url,
                    timeout=CHECK_TIMEOUT,
                ) as resp:
                    return resp.status < 500
    except Exception:
        return False


async def find_working_proxy() -> Optional[str]:
    """Найти рабочий бесплатный прокси для доступа к Telegram API.

    Возвращает строку вида "http://host:port" или "socks5://host:port",
    либо None, если прокси не найден.
    """
    all_proxies: list[tuple[str, str]] = []  # (proxy, type)

    async with aiohttp.ClientSession() as session:
        for url in PROXY_SOURCES:
            proxy_type = "http"
            if "socks5" in url:
                proxy_type = "socks5"
            elif "socks4" in url:
                proxy_type = "socks4"

            proxies = await _fetch_proxy_list(session, url)
            for p in proxies:
                all_proxies.append((p, proxy_type))
            logger.info(f"Получено {len(proxies)} прокси из {url}")

    logger.info(f"Всего прокси для проверки: {len(all_proxies)}")

    # Проверяем прокси параллельно (ограничиваем количество)
    tasks = []
    for proxy, proxy_type in all_proxies[:MAX_PROXIES_TO_CHECK]:
        tasks.append(_check_proxy(proxy, proxy_type))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    for (proxy, proxy_type), is_working in zip(all_proxies[:MAX_PROXIES_TO_CHECK], results):
        if is_working is True:
            proxy_url = f"{proxy_type}://{proxy}"
            logger.info(f"Найден рабочий прокси: {proxy_url}")
            return proxy_url

    logger.warning("Не удалось найти рабочий прокси")
    return None