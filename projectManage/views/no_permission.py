from django.shortcuts import  render


def no_permission(request):
    return render(request, "projectManage_v2/no_permission.html")
