from dashboard.models import  Project # dashboard_project 对应 model

def sidebar_projects(request):
    projects = Project.objects.all().values("id", "name")
    return {
        "sidebar_projects": projects
    }
