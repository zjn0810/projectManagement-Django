from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required

from projectManage.forms import ProjectForm
from projectManage.models import Project


# =========================
# 列表：不做任何权限过滤
# =========================
@login_required
def project_list(request):
    projects = Project.objects.filter(is_deleted=False).order_by("-id")

    return render(request, "projectManage_v2/project_list.html", {
        "projects": projects
    })


@login_required
def project_add(request):
    form = ProjectForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.created_by = request.user
        project.updated_by = request.user
        project.save()
        return redirect("pm_project_detail", pk=project.pk)

    return render(request, "projectManage_v2/project_form.html", {
        "form": form,
        "title": "新增项目",
    })


# =========================
# 编辑：可选限制（通常建议限制）
# =========================
@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)

    # 非超级管理员只能编辑自己的
    if not request.user.is_superuser and project.created_by != request.user:
        return redirect("pm_project_list")

    form = ProjectForm(request.POST or None, instance=project)

    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.updated_by = request.user
        project.save()
        return redirect("pm_project_list")

    return render(request, "projectManage_v2/project_form.html", {
        "form": form,
        "project": project,
        "title": "编辑项目",
    })


# =========================
# 删除：你真正要控制的地方
# =========================
@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)

    # 核心权限控制：只能删自己的（superuser除外）
    if not request.user.is_superuser and project.created_by != request.user:
        return redirect("pm_project_list")

    if request.method == "POST":
        project.is_deleted = True
        project.save(update_fields=["is_deleted"])
        return redirect("pm_project_list")

    return render(request, "projectManage_v2/project_confirm_delete.html", {
        "project": project
    })
