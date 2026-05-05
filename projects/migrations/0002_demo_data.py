from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone

DEMO_PASSWORD = "teamfinder123"


def create_demo_data(apps, schema_editor):
    User = apps.get_model("users", "User")
    Project = apps.get_model("projects", "Project")
    Skill = apps.get_model("projects", "Skill")

    users_data = [
        {
            "email": "anna@example.com",
            "name": "Анна",
            "surname": "Иванова",
            "about": "Frontend-разработчик, люблю удобные интерфейсы и дизайн-системы.",
            "phone": "+7 900 111-22-33",
            "github_url": "https://github.com/anna-teamfinder",
        },
        {
            "email": "ivan@example.com",
            "name": "Иван",
            "surname": "Петров",
            "about": "Backend-разработчик на Python и Django.",
            "phone": "+7 900 222-33-44",
            "github_url": "https://github.com/ivan-teamfinder",
        },
        {
            "email": "maria@example.com",
            "name": "Мария",
            "surname": "Смирнова",
            "about": "Менеджер проектов и аналитик, помогаю командам запускать MVP.",
            "phone": "+7 900 333-44-55",
            "github_url": "https://github.com/maria-teamfinder",
        },
    ]

    users = {}
    for data in users_data:
        user, created = User.objects.get_or_create(email=data["email"], defaults=data)
        if created:
            user.password = make_password(DEMO_PASSWORD)
            user.date_joined = timezone.now()
            user.save(update_fields=["password", "date_joined"])
        users[data["email"]] = user

    skill_names = ["Django", "PostgreSQL", "JavaScript", "HTML", "CSS", "Docker", "REST API"]
    skills = {name: Skill.objects.get_or_create(name=name)[0] for name in skill_names}

    projects_data = [
        {
            "owner": "anna@example.com",
            "name": "UI Kit для учебных проектов",
            "description": "Нужна команда для разработки набора переиспользуемых компонентов и страниц.",
            "skills": ["HTML", "CSS", "JavaScript"],
        },
        {
            "owner": "ivan@example.com",
            "name": "API для трекера привычек",
            "description": "Пишем Django-приложение с PostgreSQL, авторизацией и REST API.",
            "skills": ["Django", "PostgreSQL", "REST API", "Docker"],
        },
        {
            "owner": "maria@example.com",
            "name": "Сервис подбора команды",
            "description": "MVP платформы, где студенты находят проекты и участников по навыкам.",
            "skills": ["Django", "JavaScript", "PostgreSQL"],
        },
    ]

    for data in projects_data:
        project, _ = Project.objects.get_or_create(
            owner=users[data["owner"]],
            name=data["name"],
            defaults={"description": data["description"], "status": "open"},
        )
        project.skills.set([skills[name] for name in data["skills"]])


def remove_demo_data(apps, schema_editor):
    User = apps.get_model("users", "User")
    User.objects.filter(email__in=["anna@example.com", "ivan@example.com", "maria@example.com"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("users", "0001_initial"),
        ("projects", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_demo_data, remove_demo_data),
    ]
