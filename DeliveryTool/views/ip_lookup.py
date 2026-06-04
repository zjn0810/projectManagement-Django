import json
from urllib.error import URLError
from urllib.request import urlopen

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def _get_client_ip(request: HttpRequest) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "").strip()


def ip_lookup(request: HttpRequest) -> HttpResponse:
    ip = (request.GET.get("ip") or "").strip()
    auto_ip = _get_client_ip(request)
    target_ip = ip or auto_ip

    result = None
    error = None

    if target_ip:
        url = f"http://ip-api.com/json/{target_ip}?lang=zh-CN"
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
                    "org": data.get("org"),
                    "as": data.get("as"),
                }
            else:
                error = data.get("message") or "查询失败"
        except URLError:
            error = "查询超时或网络不可用"
    else:
        error = "未获取到 IP"

    return render(
        request,
        "DeliveryTool/ip_lookup.html",
        {
            "ip": ip,
            "auto_ip": auto_ip,
            "result": result,
            "error": error,
        },
    )
