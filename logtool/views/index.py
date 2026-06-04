# -*- coding: utf-8 -*-
from django.shortcuts import render

# 首页视图
def index(request):
    return render(request, "logtool/index.html")