from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создаёт демо-пользователей и проекты через миграцию с тестовыми данными."

    def handle(self, *args, **options):
        call_command("migrate")
        self.stdout.write(self.style.SUCCESS("Демо-данные готовы. Пароль: teamfinder123"))
