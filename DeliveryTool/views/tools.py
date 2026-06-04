from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def tools(request: HttpRequest) -> HttpResponse:
    return render(request, "DeliveryTool/tools.html")
