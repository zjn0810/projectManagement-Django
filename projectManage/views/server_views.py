from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from projectManage.forms import ServerAssetForm
from projectManage.models import Project, ServerAsset
from projectManage.services.server_service import (
    get_project_stats,
    get_sn_values,
    import_server_config,
    import_servers_from_table,
)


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


def server_add(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    form = ServerAssetForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        server = form.save(commit=False)
        server.project = project
        server.save()
        return redirect("pm_project_detail", pk=project.pk)

    return render(
        request,
        "projectManage_v2/server_form.html",
        {"form": form, "project": project, "title": "新增服务器"},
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

def server_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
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
        {"project": project, "result": result, "error": error},
    )


def server_config_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    result = None
    error = None

    if request.method == "POST":
        upload = request.FILES.get("file")

        if not upload:
            error = "请选择配置文件"
        else:
            try:
                result = import_server_config(project, upload)
            except ValueError as exc:
                error = str(exc)

    return render(
        request,
        "projectManage_v2/server_config_import.html",
        {"project": project, "result": result, "error": error},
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


