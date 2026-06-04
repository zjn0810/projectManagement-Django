from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def love_ppt(request: HttpRequest) -> HttpResponse:
    return render(request, "DeliveryTool/love_ppt.html")
