from django.shortcuts import get_object_or_404
from django.urls import path
from django.contrib.auth import views as auth_views
from projectManage.views import (project_views, repair_views,
                                 server_views, statistics_views,
                                 repair_search_by_date, repair_monthly_chart,
                                 repair_quick_add, no_permission)
from django.http import JsonResponse
from .models import Project

def project_servers_api(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    servers = project.servers.filter(is_deleted=False).values("id", "sn")
    return JsonResponse({"servers": list(servers)})
urlpatterns = [
    path("", project_views.project_list, name="pm_project_list"),
    path("projects/add/", project_views.project_add, name="pm_project_add"),
    path("projects/<int:pk>/", server_views.project_detail, name="pm_project_detail"),
    path("projects/<int:pk>/edit/", project_views.project_edit, name="pm_project_edit"),
    path("projects/<int:pk>/delete/", project_views.project_delete, name="pm_project_delete"),
    path("projects/<int:project_pk>/servers/add/", server_views.server_add, name="pm_server_add"),
    path("projects/<int:project_pk>/servers/import/", server_views.server_import, name="pm_server_import"),
    path("projects/<int:project_pk>/servers/sn-list/", server_views.sn_list, name="pm_sn_list"),
    path("projects/<int:project_pk>/repairs/", repair_views.repair_list, name="pm_repair_list"),
    path("projects/<int:project_pk>/repairs/add/", repair_views.repair_add, name="pm_repair_add"),
    path(
        "projects/<int:project_pk>/servers/<int:server_pk>/repairs/add/",
        repair_views.repair_add,
        name="pm_server_repair_add",
    ),
    path(
        "<int:project_pk>/server/<int:pk>/edit/",
        server_views.server_edit,
        name="pm_server_edit",
    ),
    path(
        "<int:project_pk>/repair/<int:pk>/",
        repair_views.repair_detail,
        name="pm_repair_detail",
    ),
    path("projects/<int:project_pk>/repairs/<int:pk>/edit/", repair_views.repair_edit, name="pm_repair_edit"),
    path("projects/<int:project_pk>/repairs/<int:pk>/delete/", repair_views.repair_delete, name="pm_repair_delete"),

    path("ops/", statistics_views.ops_dashboard_page, name="ops_dashboard"),
    path("api/ops/dashboard/", statistics_views.ops_dashboard_api, name="ops_dashboard_api"),

    path("server-repair-stats/", statistics_views.project_server_repair_stats, name="server_repair_stats"),
    path("server_repair_timeline/", statistics_views.repair_timeline_view, name='server_repair_timeline'),
    path("api/sn-suggest/", statistics_views.sn_suggest_view, name='sn_suggest'),
    path("repair/repair_search_by_date/", repair_search_by_date.repair_stats, name="repair_search_by_date"),
    path("repair/repair_monthly_chart/",repair_monthly_chart.monthly_fault_chart, name="repair_monthly_chart"),
    path("repair/quick_add/", repair_quick_add.repair_quick_add, name="pm_repair_quick_add"),
    path("repair/servers_ajax/", repair_quick_add.repair_servers_ajax, name="pm_repair_servers_ajax"),

    path("no_permission/",no_permission.no_permission, name="no_permission"),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
    path(
        "servers/config/template/",
        server_views.server_config_template,
        name="pm_server_config_template",
    ),
    path("project/<int:project_pk>/servers/export/", server_views.server_config_export, name="pm_server_config_export"),
    path("assets/", server_views.asset_list, name="pm_asset_list"),
    path('api/save-checkbox-state/', server_views.save_checkbox_state, name='save_checkbox_state'),
    path('api/load-checkbox-state/<str:project_id>/', server_views.load_checkbox_state, name='load_checkbox_state'),
    path('api/server/<int:server_id>/update-sn/', server_views.update_server_sn, name='update_server_sn'),
    path("sn-reverse-lookup/", server_views.sn_reverse_lookup, name="sn_reverse_lookup"),
]
