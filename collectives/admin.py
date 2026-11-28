from django.contrib import admin

from .models import Collective


@admin.register(Collective)
class CollectiveAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'selection_date']
    list_filter = ['category']
    search_fields = ['name']
