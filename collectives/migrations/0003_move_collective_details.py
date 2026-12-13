import re

from django.db import migrations


def move_details(apps, schema_editor):
    collective_model = apps.get_model('collectives', 'Collective')
    database = schema_editor.connection.alias
    for card in collective_model.objects.using(database).iterator():
        description = card.description
        leader = re.search(
            r'(?:^|\n|(?<=\. ))(Тренер|Капитан команды|Руководитель(?: коллектива)?)\s*[—:]\s*([^\n]+)',
            description,
        )
        if leader:
            card.leader = leader[2].strip().rstrip('.')
            if leader[1] == 'Капитан команды':
                card.leader_role = leader[1]
            description = description[:leader.start()] + description[leader.end():]

        schedule = re.search(
            r'^Отбор в 2027 году — (\d{1,2})((?:, \d{1,2})*(?: и \d{1,2})?) сентября'
            r'(?:, резервный день — (\d{1,2}) сентября)?'
            r'(?:, |\. (?:Начало в |Время ))(\d{2}:\d{2}(?:–\d{2}:\d{2})?)\.$',
            description,
            re.MULTILINE,
        )
        if schedule and card.selection_date and card.selection_date.isoformat() == f'2027-09-{int(schedule[1]):02}':
            card.selection_time = schedule[4]
            extra_days = re.findall(r'\d+', schedule[2])
            notes = []
            if extra_days:
                notes.append(f'Дополнительные даты: {", ".join(extra_days)} сентября 2027 года.')
            if schedule[3]:
                notes.append(f'Резервная дата: {schedule[3]} сентября 2027 года.')
            card.selection_notes = '\n'.join(notes)
            description = description[:schedule.start()] + description[schedule.end():]
        else:
            demo_time = re.search(r'^Демонстрационное время отбора — (\d{2}:\d{2})\.$', description, re.MULTILINE)
            if demo_time:
                card.selection_time = demo_time[1]
                card.selection_notes = 'Демонстрационное расписание.'
                description = description[:demo_time.start()] + description[demo_time.end():]
            historic_schedule = re.search(r'^Отбор по объявлению 2025 года — .+$', description, re.MULTILINE)
            if historic_schedule:
                card.selection_notes = historic_schedule[0]
                description = description[:historic_schedule.start()] + description[historic_schedule.end():]

        if leader or description != card.description:
            card.description = re.sub(r'\n{3,}', '\n\n', description).strip()
            card.save(
                using=database,
                update_fields=['description', 'leader', 'leader_role', 'selection_time', 'selection_notes'],
            )


class Migration(migrations.Migration):
    dependencies = [('collectives', '0002_structure_collective_details')]
    operations = [migrations.RunPython(move_details)]
