from django.shortcuts import render
def repair_list(request):
    return render(request, 'serverManage/repair_list.html')
