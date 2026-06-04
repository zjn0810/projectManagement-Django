import traceback
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

def user_login(request):
    error = None

    try:
        if request.method == "POST":
            username = request.POST.get("username", "")
            password = request.POST.get("password", "")

            print("LOGIN DEBUG:", username, password)

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                return redirect("/pm")
            else:
                error = "账号或密码错误"

    except Exception as e:
        print("LOGIN ERROR:", e)
        traceback.print_exc()
        error = "系统异常，请查看日志"

    return render(request, "login.html", {"error": error})
