from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from openpyxl import Workbook
from django.http import HttpResponse
from projectManage.forms import ServerAssetForm
from projectManage.models import Project, ServerAsset
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from projectManage.services.server_service import (
    get_project_stats,
    get_sn_values,
    import_server_config,
    import_servers_from_table, preview_import_server_config,
)

def can_modify_project(user, project):
    """
    超级管理员：全部权限
    普通用户：仅自己创建的项目
    """
    return user.is_superuser or project.created_by == user

def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)
    servers = project.servers.filter(is_deleted=False).order_by("sn")
    stats = get_project_stats(project)

    return render(
        request,
        "projectManage_v2/project_detail.html",
        {
            "project": project,
            "servers": servers,
            "stats": stats,
        },
    )

@login_required
def server_add(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以新增服务器。")

    form = ServerAssetForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        server = form.save(commit=False)
        server.project = project
        server.save()
        return redirect("pm_project_detail", pk=project.pk)

    return render(
        request,
        "projectManage_v2/server_form.html",
        {
            "form": form,
            "project": project,
            "title": "新增服务器",
        },
    )

def server_edit(request, project_pk, pk):
    project = get_object_or_404(
        Project,
        pk=project_pk,
        is_deleted=False,
    )

    server = get_object_or_404(
        ServerAsset,
        pk=pk,
        project=project,
        is_deleted=False,
    )

    form = ServerAssetForm(
        request.POST or None,
        instance=server,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(
            "pm_server_detail",
            project_pk=project.pk,
            pk=server.pk,
        )

    return render(
        request,
        "projectManage_v2/server_form.html",
        {
            "form": form,
            "project": project,
            "server": server,
            "title": "编辑服务器",
        },
    )

@login_required
def server_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以导入服务器。")

    result = None
    error = None

    if request.method == "POST":
        upload = request.FILES.get("file")

        if not upload:
            error = "请选择CSV/XLS/XLSX文件"
        else:
            try:
                result = import_servers_from_table(project, upload)
            except ValueError as exc:
                error = str(exc)

    return render(
        request,
        "projectManage_v2/server_import.html",
        {
            "project": project,
            "result": result,
            "error": error,
        },
    )


@login_required
def server_config_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以导入配置。")

    result = None
    preview = None
    error = None

    if request.method == "POST":
        upload = request.FILES.get("file")
        action = request.POST.get("action", "import")

        if not upload:
            error = "请选择配置文件"
        else:
            try:
                if action == "preview":
                    preview = preview_import_server_config(project, upload)

                elif action == "import":
                    result = import_server_config(project, upload)

            except ValueError as exc:
                error = str(exc)

    return render(
        request,
        "projectManage_v2/server_config_import.html",
        {
            "project": project,
            "result": result,
            "preview": preview,
            "error": error,
        },
    )

def server_detail(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    server = get_object_or_404(
        ServerAsset,
        pk=pk,
        project=project,
        is_deleted=False,
    )

    return render(
        request,
        "projectManage_v2/server_detail.html",
        {"project": project, "server": server},
    )


def sn_list(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    stat_type = request.GET.get("type", "all")

    return JsonResponse(
        {
            "success": True,
            "data": get_sn_values(project, stat_type),
        }
    )


def server_config_template(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "服务器配置模板"

    headers = [
        "服务器SN",
        "服务器型号",
        "供应商",

        "机柜",
        "机位",
        "BMC_IP",

        "GPU型号",
        "GPU数量",
        "GPU_SN",

        "CPU型号",
        "内存型号",
        "内存SN",

        "系统盘型号",
        "系统盘SN",

        "数据盘型号",
        "数据盘SN",

        "业务网卡型号",
        "业务网卡SN",

        "存储网卡型号",
        "存储网卡SN",

        "计算网卡型号",
        "计算网卡SN",

        "备注",
    ]

    ws.append(headers)

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = (
        'attachment; filename="服务器配置模板.xlsx"'
    )

    wb.save(response)
    return response
