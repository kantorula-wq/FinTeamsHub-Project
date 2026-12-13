from django.core.management.base import BaseCommand
from django.db import transaction

from collectives.models import Collective


class Command(BaseCommand):
    help = 'Добавляет две демонстрационные карточки, сохраняя существующие данные.'

    @transaction.atomic
    def handle(self, *args, **options):
        examples = [
            ('demo-volleyball', 'Волейбольная сборная', Collective.Category.SPORT),
            ('demo-theatre', 'Театральная студия', Collective.Category.CREATIVE),
        ]
        created_count = 0
        for slug, name, category in examples:
            _, created = Collective.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'category': category,
                    'description': 'Демонстрационная карточка коллектива.',
                },
            )
            created_count += int(created)
        self.stdout.write(self.style.SUCCESS(f'Добавлено карточек: {created_count}'))
