from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def love_tree(request: HttpRequest) -> HttpResponse:
    return render(request, "DeliveryTool/love_tree.html")
