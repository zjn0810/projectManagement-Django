from django.shortcuts import render, redirect, get_object_or_404
from dashboard.models import Project


# dashboard主页
def dashboard(request):
    return render(request, "dashboard.html")


# 项目列表
def project_list(request):
    projects = Project.objects.all().order_by("-id")
    return render(request, "projectManage/project_list.html", {"projects": projects})


# 添加项目
def project_add(request):

    error = None

    # 用于回填
    form_data = {}

    if request.method == "POST":

        form_data = request.POST  # ⭐关键：保存回填数据

        name = request.POST.get("name")
        gpu_model = request.POST.get("gpu_model")
        server_model = request.POST.get("server_model")
        location = request.POST.get("location")
        entry_time = request.POST.get("entry_time")
        status = request.POST.get("status")
        customer_contact = request.POST.get("customer_contact")
        project_size = request.POST.get("project_size")
        owner = request.POST.get("owner")

        if not all([
            name, gpu_model, server_model, location,
            entry_time, status, customer_contact,
            project_size, owner
        ]):
            error = "请完善所有项目信息，不能有空字段"
        else:
            Project.objects.create(
                name=name,
                gpu_model=gpu_model,
                server_model=server_model,
                location=location,
                entry_time=entry_time,
                status=status,
                customer_contact=customer_contact,
                project_size=project_size,
                owner=owner,
            )
            return redirect("project_list")

    return render(request, "projectManage/project_add.html", {
        "status_choices": Project.PROJECT_STATUS,
        "error": error,
        "form_data": form_data   # ⭐传回模板
    })

# 编辑项目（状态/规模/负责人/对接人）
def project_edit(request, pk):

    project = get_object_or_404(Project, pk=pk)
    error = None

    if request.method == "POST":

        project.name = request.POST.get("name", "").strip()
        project.gpu_model = request.POST.get("gpu_model", "").strip()
        project.server_model = request.POST.get("server_model", "").strip()
        project.location = request.POST.get("location", "").strip()
        project.entry_time = request.POST.get("entry_time") or None

        project.status = request.POST.get("status")
        project.project_size = request.POST.get("project_size")
        project.owner = request.POST.get("owner")
        project.customer_contact = request.POST.get("customer_contact")

        # 必填校验
        if not all([
            project.name,
            project.gpu_model,
            project.server_model,
            project.location,
            project.status,
            project.project_size,
            project.owner,
            project.customer_contact
        ]):
            error = "请完善信息，不能有空字段"

        else:
            project.save()
            return redirect("project_list")

    return render(request, "projectManage/project_edit.html", {
        "project": project,
        "error": error
    })
# 删除项目
def project_delete(request, pk):
    Project.objects.filter(pk=pk).delete()
    return redirect("project_list")


