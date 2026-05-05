import json

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import ProjectForm
from .models import Project, Skill


def _project_queryset():
    return Project.objects.select_related("owner").prefetch_related("participants", "skills")


def project_list_view(request):
    active_skill = request.GET.get("skill", "").strip()
    projects = _project_queryset().order_by("-created_at")
    if active_skill:
        projects = projects.filter(skills__name=active_skill)

    paginator = Paginator(projects.distinct(), 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    all_skills = Skill.objects.annotate(project_count=Count("projects")).filter(project_count__gt=0)

    return render(
        request,
        "projects/project_list.html",
        {
            "projects": page_obj.object_list,
            "page_obj": page_obj,
            "all_skills": all_skills,
            "active_skill": active_skill,
        },
    )


def project_detail_view(request, pk):
    project = get_object_or_404(_project_queryset(), pk=pk)
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def project_create_view(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        return redirect("projects:detail", pk=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": False})


@login_required
def project_edit_view(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        project = form.save()
        return redirect("projects:detail", pk=project.pk)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "project": project, "is_edit": True},
    )


@login_required
@require_POST
def project_complete_view(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status", "updated_at"])
    return JsonResponse({"status": "ok"})


@login_required
@require_POST
def toggle_participate_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id == request.user.id:
        return JsonResponse(
            {"status": "error", "message": "Автор уже управляет проектом"},
            status=400,
        )

    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        participant = False
    else:
        project.participants.add(request.user)
        participant = True
    return JsonResponse({"status": "ok", "participant": participant})


@require_GET
def skill_suggestions_view(request):
    query = request.GET.get("q", "").strip()
    skills = Skill.objects.all()
    if query:
        skills = skills.filter(name__icontains=query)
    data = [{"id": skill.id, "name": skill.name} for skill in skills.order_by("name")[:10]]
    return JsonResponse(data, safe=False)


def _load_json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


@login_required
@require_POST
def project_skill_add_view(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    data = _load_json_body(request)
    skill_id = data.get("skill_id")
    name = (data.get("name") or "").strip()

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, _ = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    else:
        return JsonResponse(
            {"status": "error", "message": "Передайте skill_id или name"},
            status=400,
        )

    project.skills.add(skill)
    return JsonResponse({"id": skill.id, "name": skill.name})


@login_required
@require_POST
def project_skill_remove_view(request, pk, skill_id):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    skill = get_object_or_404(Skill, pk=skill_id)
    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})
