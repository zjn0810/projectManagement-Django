from django.urls import path

from projectManage.views import project_views, repair_views, server_views

urlpatterns = [
    path("", project_views.project_list, name="pm_project_list"),
    path("projects/add/", project_views.project_add, name="pm_project_add"),
    path("projects/<int:pk>/", server_views.project_detail, name="pm_project_detail"),
    path("projects/<int:pk>/edit/", project_views.project_edit, name="pm_project_edit"),
    path("projects/<int:pk>/delete/", project_views.project_delete, name="pm_project_delete"),
    path("projects/<int:project_pk>/servers/add/", server_views.server_add, name="pm_server_add"),
    path("projects/<int:project_pk>/servers/import/", server_views.server_import, name="pm_server_import"),
    path("projects/<int:project_pk>/servers/config/import/", server_views.server_config_import, name="pm_server_config_import"),
    path("projects/<int:project_pk>/servers/<int:pk>/", server_views.server_detail, name="pm_server_detail"),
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
]
