from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Collective
from .views import search_key


class SearchKeyTests(SimpleTestCase):
    def test_search_key_normalizes_accents_and_case(self):
        self.assertEqual(search_key('LIBERTE\u0301'), 'liberté')
        self.assertNotEqual(search_key('LIBERTE'), search_key('Liberté'))


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.sport = Collective.objects.create(
            name='Волейбол',
            slug='volleyball',
            category=Collective.Category.SPORT,
            description='Тренировки по волейболу.',
            leader='Ирина Иванова',
            selection_date=date(2027, 9, 12),
            selection_time='18:00',
            selection_place='УСК «Касаткина»',
        )
        cls.creative = Collective.objects.create(
            name='Театральная студия',
            slug='theatre',
            category=Collective.Category.CREATIVE,
            description='Занятия сценической речью.',
        )

    def test_catalog_displays_collectives_in_their_own_section(self):
        url = reverse('collectives:catalog')
        for category, expected, other in (
            (Collective.Category.SPORT, self.sport, self.creative),
            (Collective.Category.CREATIVE, self.creative, self.sport),
        ):
            with self.subTest(category=category):
                response = self.client.get(url, {'category': category})
                self.assertContains(response, expected.name)
                self.assertNotContains(response, other.name)

    def test_catalog_search_matches_cyrillic_without_case_sensitivity(self):
        response = self.client.get(reverse('collectives:catalog'), {
            'category': Collective.Category.CREATIVE,
            'q': ' тЕаТр ',
        })
        self.assertContains(response, self.creative.name)
        self.assertNotContains(response, self.sport.name)

        response = self.client.get(reverse('collectives:catalog'), {
            'category': Collective.Category.CREATIVE,
            'q': 'шахматы',
        })
        self.assertNotContains(response, self.creative.name)

    def test_catalog_search_matches_canonically_equivalent_names(self):
        collective = Collective.objects.create(
            name='Liberté',
            slug='liberte',
            category=Collective.Category.CREATIVE,
        )
        for query in ('Liberté', 'LIBERTE\u0301'):
            with self.subTest(query=query.encode('unicode_escape')):
                response = self.client.get(reverse('collectives:catalog'), {
                    'category': Collective.Category.CREATIVE,
                    'q': query,
                })
                self.assertEqual(list(response.context['collectives']), [collective])

    def test_detail_displays_leader_and_selection_schedule(self):
        response = self.client.get(
            reverse('collectives:detail', args=[self.sport.slug]),
        )
        for value in (
            self.sport.name,
            self.sport.leader,
            '12.09.2027',
            '18:00',
            self.sport.selection_place,
        ):
            with self.subTest(value=value):
                self.assertContains(response, value)

    def test_unknown_collective_returns_not_found(self):
        response = self.client.get(reverse('collectives:detail', args=['unknown']))
        self.assertEqual(response.status_code, 404)


class CollectiveAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.collective = Collective.objects.create(
            name='Гандбол',
            slug='handball',
            category=Collective.Category.SPORT,
            description='Тренировки по гандболу.',
            selection_date=date(2027, 9, 12),
        )
        cls.editor = get_user_model().objects.create_user(
            username='editor', is_staff=True,
        )
        cls.editor.user_permissions.add(Permission.objects.get(
            content_type__app_label='collectives',
            codename='change_collective',
        ))

    def setUp(self):
        self.change_url = reverse(
            'admin:collectives_collective_change', args=[self.collective.pk],
        )

    def test_anonymous_visitor_is_redirected_to_admin_login(self):
        response = self.client.get(self.change_url)
        self.assertRedirects(
            response, f"{reverse('admin:login')}?next={self.change_url}",
        )

    def test_staff_member_without_permission_cannot_edit_collective(self):
        visitor = get_user_model().objects.create_user(username='staff', is_staff=True)
        self.client.force_login(visitor)
        self.assertEqual(self.client.get(self.change_url).status_code, 403)

    def test_editor_with_permission_can_open_change_form(self):
        self.client.force_login(self.editor)
        response = self.client.get(self.change_url)
        self.assertContains(response, 'name="selection_date"')

    def test_admin_date_change_is_saved_and_displayed_in_public_card(self):
        self.client.force_login(self.editor)
        response = self.client.post(self.change_url, {
            'name': self.collective.name,
            'slug': self.collective.slug,
            'category': self.collective.category,
            'description': self.collective.description,
            'selection_date': '2027-10-08',
            'photos-TOTAL_FORMS': '0',
            'photos-INITIAL_FORMS': '0',
            '_save': 'Сохранить',
        })
        self.assertEqual(response.status_code, 302)
        self.collective.refresh_from_db()
        self.assertEqual(self.collective.selection_date, date(2027, 10, 8))

        self.client.logout()
        detail_url = reverse('collectives:detail', args=[self.collective.slug])
        self.assertContains(self.client.get(detail_url), '08.10.2027')
