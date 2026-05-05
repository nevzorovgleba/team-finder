from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("list/", views.project_list_view, name="list"),
    path("list", views.project_list_view),
    path("create-project/", views.project_create_view, name="create"),
    path("create-project", views.project_create_view),
    path("skills/", views.skill_suggestions_view, name="skill_suggestions"),
    path("<int:pk>/", views.project_detail_view, name="detail"),
    path("<int:pk>", views.project_detail_view),
    path("<int:pk>/edit/", views.project_edit_view, name="edit"),
    path("<int:pk>/edit", views.project_edit_view),
    path("<int:pk>/complete/", views.project_complete_view, name="complete"),
    path("<int:pk>/toggle-participate/", views.toggle_participate_view, name="toggle_participate"),
    path("<int:pk>/skills/add/", views.project_skill_add_view, name="skill_add"),
    path(
        "<int:pk>/skills/<int:skill_id>/remove/",
        views.project_skill_remove_view,
        name="skill_remove",
    ),
]
