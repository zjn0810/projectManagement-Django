from django.shortcuts import render
from projectManage.models import Project, RepairRecord
from django.db.models import Count
from django.db.models.functions import TruncMonth

def monthly_fault_chart(request):
    # 获取筛选参数
    project_id = request.GET.get("project_id")

    records = RepairRecord.objects.filter(is_deleted=False).select_related("server", "server__project")
    if project_id:
        records = records.filter(server__project_id=project_id)

    # 按月份统计故障数量
    monthly_data = (
        records
        .annotate(month=TruncMonth("report_time"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("month")
    )

    months = [d["month"].strftime("%Y-%m") for d in monthly_data]
    counts = [d["count"] for d in monthly_data]

    # 累计故障数折线
    cumulative = []
    total = 0
    for c in counts:
        total += c
        cumulative.append(total)

    # 下拉项目列表
    projects = Project.objects.filter(is_deleted=False).order_by("name")

    context = {
        "months": months,
        "counts": counts,
        "cumulative": cumulative,
        "projects": projects,
        "selected_project_id": project_id,
    }
    return render(request, "projectManage_v2/repair_monthly_chart.html", context)
