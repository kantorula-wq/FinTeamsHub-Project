from unicodedata import normalize

from django.shortcuts import get_object_or_404, render

from .models import Collective


def search_key(value):
    return normalize("NFC", value.casefold())


def catalog(request):
    category = request.GET.get('category', '')
    if category not in Collective.Category.values:
        category = Collective.Category.SPORT
    query = request.GET.get('q', '').strip()[:120]
    collectives = (
        Collective.objects.filter(category=category).prefetch_related('photos')
    )
    if query:
        # SQLite's default LIKE is case-insensitive only for ASCII.
        folded_query = search_key(query)
        collectives = [
            collective for collective in collectives
            if folded_query in search_key(collective.name)
        ]
    return render(request, 'collectives/catalog.html', {
        'collectives': collectives,
        'categories': Collective.Category.choices,
        'category': category,
        'query': query,
    })


def detail(request, slug):
    collective = get_object_or_404(
        Collective.objects.prefetch_related('photos'), slug=slug,
    )
    return render(request, 'collectives/detail.html', {
        'collective': collective,
        'categories': Collective.Category.choices,
        'category': collective.category,
    })
