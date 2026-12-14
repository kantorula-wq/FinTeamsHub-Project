from django.db import models


class Collective(models.Model):
    class Category(models.TextChoices):
        SPORT = 'sport', 'Спорт'
        CREATIVE = 'creative', 'Творчество'

    name = models.CharField('Название', max_length=120)
    slug = models.SlugField('Адрес карточки', max_length=120, unique=True)
    category = models.CharField('Раздел', max_length=8, choices=Category.choices)
    leader = models.CharField('Тренер или руководитель', max_length=200, blank=True)
    leader_role = models.CharField('Подпись к имени', max_length=32, blank=True)
    description = models.TextField('О коллективе')
    achievements = models.TextField('Достижения', blank=True)
    joining_instructions = models.TextField('Как вступить', blank=True)
    cover_photo = models.ImageField(
        'Фото обложки', upload_to='collectives/covers/', blank=True,
    )
    selection_date = models.DateField('Дата отбора', blank=True, null=True)
    selection_time = models.CharField('Время отбора', max_length=32, blank=True)
    selection_notes = models.TextField(
        'Дополнительные даты и условия отбора', blank=True,
    )
    selection_place = models.CharField('Место отбора', max_length=180, blank=True)
    phone = models.CharField('Телефон', max_length=32, blank=True)
    vk_url = models.URLField('Ссылка во ВКонтакте', blank=True)

    class Meta:
        ordering = ['name', 'pk']
        verbose_name = 'коллектив'
        verbose_name_plural = 'коллективы'

    def __str__(self):
        return self.name


class CollectivePhoto(models.Model):
    collective = models.ForeignKey(
        Collective, on_delete=models.CASCADE, related_name='photos',
    )
    image = models.ImageField('Фотография', upload_to='collectives/gallery/')
    caption = models.CharField('Подпись', max_length=160, blank=True)

    class Meta:
        ordering = ['pk']
        verbose_name = 'фотография коллектива'
        verbose_name_plural = 'фотографии галереи'
