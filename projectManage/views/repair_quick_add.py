from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse

from projectManage.models import Project
from projectManage.forms import RepairRecordForm
from projectManage.services.repair_service import create_repair_record


def repair_quick_add(request):
    """
    快速新增维修记录
    """
    projects = Project.objects.filter(is_deleted=False).order_by("name")

    selected_project = None
    selected_server = None
    servers = []
    error = None

    # =========================
    # POST
    # =========================
    if request.method == "POST":
        project_id = request.POST.get("project_id")

        selected_project = Project.objects.filter(
            pk=project_id,
            is_deleted=False
        ).first()

        if selected_project:
            servers = selected_project.servers.filter(
                is_deleted=False
            ).order_by("sn")

            server_id = request.POST.get("server_id")
            selected_server = servers.filter(pk=server_id).first()

        form = RepairRecordForm(request.POST, request.FILES)

        if form.is_valid() and selected_server and selected_project:
            # ✅ 关键修复：补 user + keyword调用service
            create_repair_record(
                server=selected_server,
                cleaned_data=form.cleaned_data,
                user=request.user
            )

            return redirect(
                "pm_repair_list",
                project_pk=selected_project.id
            )

        else:
            error = "请检查项目、服务器和表单内容"

    # =========================
    # GET
    # =========================
    else:
        project_id = request.GET.get("project_id")

        if project_id:
            selected_project = Project.objects.filter(
                pk=project_id,
                is_deleted=False
            ).first()

            if selected_project:
                servers = selected_project.servers.filter(
                    is_deleted=False
                ).order_by("sn")

        form = RepairRecordForm()

    # =========================
    # ⚠️ 关键：保留你原来的 template context（UI不会丢）
    # =========================
    return render(
        request,
        "projectManage_v2/repair_quick_form.html",
        {
            "title": "快速新增维修记录",  # ✅ 你页面标题来源
            "projects": projects,
            "selected_project": selected_project,
            "servers": servers,
            "selected_server": selected_server,
            "form": form,
            "error": error,
        },
    )


# =========================
# AJAX 不动
# =========================
def repair_servers_ajax(request):
    project_id = request.GET.get("project_id")

    if not project_id:
        return JsonResponse({"servers": []})

    project = Project.objects.filter(
        pk=project_id,
        is_deleted=False
    ).first()

    if not project:
        return JsonResponse({"servers": []})

    servers = project.servers.filter(
        is_deleted=False
    ).order_by("sn")

    data = [
        {
            "id": s.id,
            "sn": s.sn,
            "supplier": s.supplier or ""
        }
        for s in servers
    ]

    return JsonResponse({"servers": data})
