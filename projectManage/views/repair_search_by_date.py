from django.shortcuts import render
from projectManage.models import Project, RepairRecord

def repair_stats(request):
    project_id = request.GET.get("project_id")
    start_time = request.GET.get("start_time")
    end_time = request.GET.get("end_time")
    completion_status = request.GET.get("completion_status")  # 新增

    records = RepairRecord.objects.filter(is_deleted=False).select_related("server","server__project")

    if project_id:
        records = records.filter(server__project_id=project_id)
    if start_time:
        records = records.filter(report_time__gte=start_time)
    if end_time:
        records = records.filter(report_time__lte=end_time)
    if completion_status == "done":
        records = records.filter(is_completed="done")
    elif completion_status == "not_done":
        records = records.filter(is_completed__in=["pending","doing"])

    records = records.order_by("-report_time","-id")
    projects = Project.objects.filter(is_deleted=False).order_by("name")

    context = {
        "records": records,
        "projects": projects,
        "selected_project_id": project_id,
        "start_time": start_time,
        "end_time": end_time,
        "completion_status": completion_status,  # 前端选中值
    }
    return render(request, "projectManage_v2/repair_search_by_date.html", context)
