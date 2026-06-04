from django.shortcuts import render

def device_detail(request):
    return render(request, 'serverManage/device_detail.html')
