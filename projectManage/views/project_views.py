from django.shortcuts import get_object_or_404, redirect, render

from projectManage.forms import ProjectForm
from projectManage.models import Project


def project_list(request):
    projects = Project.objects.filter(is_deleted=False).order_by("-id")
    return render(request, "projectManage_v2/project_list.html", {"projects": projects})


def project_add(request):
    form = ProjectForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        if request.user.is_authenticated:
            project.created_by = request.user
            project.updated_by = request.user
        project.save()
        return redirect("pm_project_detail", pk=project.pk)

    return render(
        request,
        "projectManage_v2/project_form.html",
        {"form": form, "title": "新增项目"},
    )


def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)
    form = ProjectForm(request.POST or None, instance=project)

    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        if request.user.is_authenticated:
            project.updated_by = request.user
        project.save()
        return redirect("pm_project_list")

    return render(
        request,
        "projectManage_v2/project_form.html",
        {"form": form, "project": project, "title": "编辑项目"},
    )


def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)

    if request.method == "POST":
        project.is_deleted = True
        project.save(update_fields=["is_deleted", "updated_at"])
        return redirect("pm_project_list")

    return render(request, "projectManage_v2/project_confirm_delete.html", {"project": project})
