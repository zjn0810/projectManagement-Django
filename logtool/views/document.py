# -*- coding: utf-8 -*-
from django.shortcuts import render

# 首页视图
def document(request):
    return render(request, "logtool/document.html")