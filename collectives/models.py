from django.db import models


class Collective(models.Model):
    class Category(models.TextChoices):
        SPORT = 'sport', 'Спорт'
        CREATIVE = 'creative', 'Творчество'

    name = models.CharField('Название', max_length=120)
    slug = models.SlugField('Адрес карточки', max_length=120, unique=True)
    category = models.CharField('Раздел', max_length=8, choices=Category.choices)
    description = models.TextField('Описание')
    selection_date = models.DateField('Дата отбора', blank=True, null=True)
    selection_place = models.CharField('Место отбора', max_length=180, blank=True)
    phone = models.CharField('Телефон', max_length=32, blank=True)
    vk_url = models.URLField('Ссылка во ВКонтакте', blank=True)

    class Meta:
        ordering = ['name', 'pk']
        verbose_name = 'коллектив'
        verbose_name_plural = 'коллективы'

    def __str__(self):
        return self.name
