from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from projectManage.forms import RepairRecordForm
from projectManage.models import Project, RepairRecord, ServerAsset
from projectManage.services.repair_service import (
    create_repair_record,
    soft_delete_repair_record,
    update_repair_record,
)


# =========================
# 列表
# =========================
def repair_list(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    records = (
        RepairRecord.objects.filter(server__project=project, is_deleted=False)
        .select_related("server")
        .order_by("-report_time", "-id")
    )

    return render(
        request,
        "projectManage_v2/repair_list.html",
        {
            "project": project,
            "records": records,
        },
    )


# =========================
# 新增维修记录（已修复核心 bug）
# =========================
def repair_add(request, project_pk, server_pk=None):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    servers = project.servers.filter(is_deleted=False).order_by("sn")
    selected_server = None

    if server_pk:
        selected_server = get_object_or_404(
            ServerAsset,
            pk=server_pk,
            project=project,
            is_deleted=False
        )

    form = RepairRecordForm(request.POST or None, request.FILES or None)
    error = None

    if request.method == "POST" and form.is_valid():

        server_id = request.POST.get("server_id")

        selected_server = get_object_or_404(
            ServerAsset,
            pk=server_id,
            project=project,
            is_deleted=False
        )

        # =========================
        # ⚠️ 关键修复：必须 keyword 传参
        # =========================
        create_repair_record(
            server=selected_server,
            cleaned_data=form.cleaned_data,
            user=request.user
        )

        return redirect("pm_repair_list", project_pk=project.pk)

    if request.method == "POST" and not form.is_valid():
        error = "请检查维修记录表单"

    return render(
        request,
        "projectManage_v2/repair_form.html",
        {
            "project": project,
            "servers": servers,
            "selected_server": selected_server,
            "form": form,
            "error": error,
            "title": "新增维修记录",
        },
    )


# =========================
# 编辑
# =========================
def repair_edit(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    record = get_object_or_404(
        RepairRecord.objects.select_related("server"),
        pk=pk,
        server__project=project,
        is_deleted=False,
    )

    form = RepairRecordForm(
        request.POST or None,
        request.FILES or None,
        instance=record,
    )

    if request.method == "POST" and form.is_valid():
        update_repair_record(record, form.cleaned_data, request.user)
        return redirect("pm_repair_list", project_pk=project.pk)

    return render(
        request,
        "projectManage_v2/repair_form.html",
        {
            "project": project,
            "servers": [record.server],
            "selected_server": record.server,
            "record": record,
            "form": form,
            "title": "编辑维修记录",
        },
    )


# =========================
# 详情
# =========================
def repair_detail(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    record = get_object_or_404(
        RepairRecord.objects.select_related("server"),
        pk=pk,
        server__project=project,
        is_deleted=False,
    )

    return render(
        request,
        "projectManage_v2/repair_detail.html",
        {
            "project": project,
            "record": record,
        },
    )


# =========================
# 删除（权限保留）
# =========================
def repair_delete(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    record = get_object_or_404(
        RepairRecord,
        pk=pk,
        server__project=project,
        is_deleted=False,
    )

    if request.method == "POST":
        try:
            soft_delete_repair_record(record, request.user)
            return redirect("pm_repair_list", project_pk=project.pk)

        except PermissionDenied:
            return render(
                request,
                "projectManage_v2/repair_confirm_delete.html",
                {
                    "project": project,
                    "record": record,
                    "error": "无权限删除该维修记录",
                },
            )

    return render(
        request,
        "projectManage_v2/repair_confirm_delete.html",
        {
            "project": project,
            "record": record,
        },
    )
