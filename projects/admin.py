from django.contrib import admin

from .models import Project, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "created_at")
    list_filter = ("status", "skills")
    search_fields = ("name", "description", "owner__email", "owner__name", "owner__surname")
    filter_horizontal = ("participants", "skills")
    date_hierarchy = "created_at"
