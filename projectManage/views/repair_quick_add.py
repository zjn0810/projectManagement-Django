from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required  # 🔒 引入权限装饰器

from projectManage.models import Project
from projectManage.forms import RepairRecordForm
from projectManage.services.repair_service import create_repair_record


@login_required  # 🔒 确保 request.user 必须存在且有效
def repair_quick_add(request):
    """
    快速新增维修记录
    """
    # 基础下拉菜单数据
    projects = Project.objects.filter(is_deleted=False).order_by("name")

    # 初始化上下文变量
    selected_project = None
    selected_server = None
    servers = []
    error = None

    # =========================
    # POST 请求处理
    # =========================
    if request.method == "POST":
        project_id = request.POST.get("project_id")
        server_id = request.POST.get("server_id")

        # 1. 查找项目
        selected_project = Project.objects.filter(
            pk=project_id,
            is_deleted=False
        ).first()

        if selected_project:
            # 2. 联动查找该项目下的服务器列表（用于 POST 失败时回显下拉框）
            servers = selected_project.servers.filter(is_deleted=False).order_by("sn")
            # 3. 锁定当前选中的服务器
            selected_server = servers.filter(pk=server_id).first()

        # 4. 绑定 POST 数据与文件
        form = RepairRecordForm(request.POST, request.FILES)

        # 5. 严格验证
        if form.is_valid():
            if selected_project and selected_server:
                # ✅ 业务层调用
                create_repair_record(
                    server=selected_server,
                    cleaned_data=form.cleaned_data,
                    user=request.user
                )
                return redirect("pm_repair_list", project_pk=selected_project.id)
            else:
                error = "所选的项目或服务器不存在，请重新选择。"
        else:
            # 💡 表单本身验证失败，可以直接在前端通过 {{ form.errors }} 展示具体哪个字段错了
            error = "表单数据校验失败，请检查输入内容。"

    # =========================
    # GET 请求处理
    # =========================
    else:
        project_id = request.GET.get("project_id")

        if project_id:
            selected_project = Project.objects.filter(
                pk=project_id,
                is_deleted=False
            ).first()

            if selected_project:
                servers = selected_project.servers.filter(is_deleted=False).order_by("sn")

        form = RepairRecordForm()

    # =========================
    # 渲染页面（上下文保持原样，UI 100% 兼容）
    # =========================
    return render(
        request,
        "projectManage_v2/repair_quick_form.html",
        {
            "title": "快速新增维修记录",
            "projects": projects,
            "selected_project": selected_project,
            "servers": servers,
            "selected_server": selected_server,  # ✅ 完美支持 POST 失败后的高亮回显
            "form": form,
            "error": error,
        },
    )


# =========================
# AJAX 保持不动
# =========================
def repair_servers_ajax(request):
    project_id = request.GET.get("project_id")

    if not project_id:
        return JsonResponse({"servers": []})

    project = Project.objects.filter(pk=project_id, is_deleted=False).first()
    if not project:
        return JsonResponse({"servers": []})

    servers = project.servers.filter(is_deleted=False).order_by("sn")

    data = [
        {
            "id": s.id,
            "sn": s.sn,
            "supplier": s.supplier or ""
        }
        for s in servers
    ]

    return JsonResponse({"servers": data})
