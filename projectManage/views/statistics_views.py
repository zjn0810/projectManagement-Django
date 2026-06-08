from django.db.models import Count, Q
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.shortcuts import render

from projectManage.models import Project, ServerAsset, RepairRecord
from projectManage.services.statistics_service import (
    ProjectStatsService,
    get_dashboard_data,
)


def ops_dashboard_page(request):
    return render(request, "projectManage_v2/ops_dashboard.html")


def ops_dashboard_api(request):
    return JsonResponse({
        "projects": get_dashboard_data()
    })


def project_server_repair_stats(request):
    projects = Project.objects.filter(is_deleted=False).order_by("name")

    selected_project_id = request.GET.get("project_id")

    # 默认选最后一个项目
    if not selected_project_id:
        last_project = projects.last()
        if last_project:
            selected_project_id = last_project.id

    server_stats = []

    if selected_project_id:
        stats_service = ProjectStatsService(selected_project_id)
        server_stats = stats_service.server_repair_counts()

    return render(
        request,
        "projectManage_v2/server_repair_status.html",
        {
            "projects": projects,
            "selected_project_id": selected_project_id,
            "server_stats": server_stats,
        },
    )


def repair_timeline_view(request):
    sn = request.GET.get("sn", "").strip()

    records = []
    server = None

    base_queryset = RepairRecord.objects.filter(is_deleted=False)

    # ✅ 只有搜索时才查
    if sn:
        server = ServerAsset.objects.filter(sn__icontains=sn).first()

        if server:
            records = (
                base_queryset
                .filter(server=server)
                .order_by("-report_time")
            )

    return render(
        request,
        "projectManage_v2/server_repair_timeline.html",
        {
            "sn": sn,
            "server": server,
            "records": records,
        },
    )


@require_GET
def sn_suggest_view(request):
    query = request.GET.get("q", "").strip()

    if not query:
        return JsonResponse({"results": []})

    matches = ServerAsset.objects.filter(sn__icontains=query)[:10]

    return JsonResponse({
        "results": [
            {"sn": s.sn, "id": s.id}
            for s in matches
        ]
    })
