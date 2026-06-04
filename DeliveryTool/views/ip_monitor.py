import json
import os
import re
import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple
from urllib.error import URLError
from urllib.request import urlopen

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


LOG_LINE_RE = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<time>[^\]]+)\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+(?P<proto>[^"]+)"\s+(?P<status>\d+)\s+(?P<size>\S+)\s+"(?P<referer>[^"]*)"\s+"(?P<ua>[^"]*)"$'
)


MOBILE_TOKENS = (
    "Mobile",
    "iPhone",
    "Android",
    "iPad",
    "iPod",
    "MicroMessenger",
    "Windows Phone",
)

BOT_TOKENS = (
    "bot",
    "spider",
    "crawler",
    "Censys",
    "Check",
    "scanner",
)


@dataclass
class Visit:
    ip: str
    time: str
    method: str
    path: str
    status: str
    ua: str
    device: str


_IP_CACHE: Dict[str, Tuple[float, Optional[dict]]] = {}
_CACHE_TTL = 60 * 60 * 6  # 6 hours


def _tail_lines(path: str, limit: int) -> List[str]:
    if limit <= 0:
        return []
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        end = f.tell()
        size = 0
        block = 1024
        data = b""
        while end > 0 and data.count(b"\n") <= limit:
            size = min(block, end)
            end -= size
            f.seek(end)
            data = f.read(size) + data
        lines = data.splitlines()[-limit:]
    return [line.decode("utf-8", errors="ignore") for line in lines]


def _device_from_ua(ua: str) -> str:
    ua_lower = ua.lower()
    for token in BOT_TOKENS:
        if token.lower() in ua_lower:
            return "Bot"
    for token in MOBILE_TOKENS:
        if token.lower() in ua_lower:
            return "Mobile"
    return "Desktop"


def _fetch_ip_geo(ip: str) -> Optional[dict]:
    now = time.time()
    cached = _IP_CACHE.get(ip)
    if cached and now - cached[0] < _CACHE_TTL:
        return cached[1]

    url = f"http://ip-api.com/json/{ip}?lang=zh-CN"
    try:
        with urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if data.get("status") == "success":
            result = {
                "ip": data.get("query"),
                "country": data.get("country"),
                "region": data.get("regionName"),
                "city": data.get("city"),
                "isp": data.get("isp"),
            }
        else:
            result = None
    except URLError:
        result = None

    _IP_CACHE[ip] = (now, result)
    return result


def _parse_lines(lines: Iterable[str], include_static: bool) -> List[Visit]:
    visits: List[Visit] = []
    for line in lines:
        m = LOG_LINE_RE.match(line)
        if not m:
            continue
        path = m.group("path")
        if not include_static and path.startswith("/static/"):
            continue
        visits.append(
            Visit(
                ip=m.group("ip"),
                time=m.group("time"),
                method=m.group("method"),
                path=path,
                status=m.group("status"),
                ua=m.group("ua"),
                device=_device_from_ua(m.group("ua")),
            )
        )
    return visits


def _summarize(visits: List[Visit], geo_map: Dict[str, Optional[dict]]) -> dict:
    by_country: Dict[str, int] = {}
    by_region: Dict[str, int] = {}
    by_device: Dict[str, int] = {}

    for v in visits:
        geo = geo_map.get(v.ip)
        country = (geo or {}).get("country") or "未知"
        region = (geo or {}).get("region") or "未知"
        by_country[country] = by_country.get(country, 0) + 1
        by_region[region] = by_region.get(region, 0) + 1
        by_device[v.device] = by_device.get(v.device, 0) + 1

    def _top(mapping: Dict[str, int], limit: int = 10) -> List[Tuple[str, int]]:
        return sorted(mapping.items(), key=lambda x: x[1], reverse=True)[:limit]

    return {
        "country": _top(by_country),
        "region": _top(by_region),
        "device": _top(by_device, limit=10),
    }


def ip_monitor(request: HttpRequest) -> HttpResponse:
    log_path = request.GET.get("log") or "/www/wwwlogs/DeliverToolPro.log"
    limit = int(request.GET.get("limit") or 200)
    include_static = request.GET.get("static") == "1"
    unique = request.GET.get("unique") != "0"

    error = None
    visits: List[Visit] = []
    if os.path.exists(log_path):
        try:
            lines = _tail_lines(log_path, limit)
            visits = _parse_lines(lines, include_static)
        except OSError:
            error = "无法读取日志文件"
    else:
        error = "日志文件不存在"

    if unique:
        seen = set()
        uniq_visits = []
        for v in visits:
            if v.ip in seen:
                continue
            seen.add(v.ip)
            uniq_visits.append(v)
        visits = uniq_visits

    geo_map = {}
    for v in visits:
        geo_map[v.ip] = _fetch_ip_geo(v.ip)

    summary = _summarize(visits, geo_map)

    return render(
        request,
        "DeliveryTool/ip_monitor.html",
        {
            "log_path": log_path,
            "limit": limit,
            "include_static": include_static,
            "unique": unique,
            "visits": visits,
            "geo_map": geo_map,
            "summary": summary,
            "error": error,
        },
    )
