from django.contrib import admin

from .models import Collective, CollectivePhoto


class CollectivePhotoInline(admin.TabularInline):
    model = CollectivePhoto
    extra = 1


@admin.register(Collective)
class CollectiveAdmin(admin.ModelAdmin):
    inlines = [CollectivePhotoInline]
    list_display = ['name', 'category', 'selection_date']
    list_filter = ['category']
    search_fields = ['name', 'leader']
    fieldsets = [
        ('Коллектив', {
            'fields': [
                'name', 'slug', 'category', 'leader', 'leader_role',
                'description', 'achievements', 'cover_photo',
            ],
        }),
        ('Расписание отбора', {
            'fields': [
                'selection_date', 'selection_time', 'selection_place',
                'selection_notes', 'joining_instructions',
            ],
        }),
        ('Контакты', {'fields': ['phone', 'vk_url']}),
    ]
