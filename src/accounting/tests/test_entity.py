from datetime import date
from random import choice
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.urls import reverse

from accounting.io.io_core import get_localdate
from accounting.models import EntityModel
from accounting.tests.base import DjangoLedgerBaseTest
from accounting.urls.entity import urlpatterns as entity_urls

UserModel = get_user_model()


class EntityModelTests(DjangoLedgerBaseTest):

    def setUp(self) -> None:
        super().setUp()

        self.ENTITY_URL_PATTERN = {
            p.name: set(p.pattern.converters.keys()) for p in entity_urls
        }

    # CLOSING ENTRY Tests...
    def test_closing_entry_dates_meta_key(self):
        self.logger.info('test_closing_entry_dates_meta_key...')
        for entity_model in self.ENTITY_MODEL_QUERYSET:
            self.assertTrue(isinstance(entity_model.meta, dict))
            self.assertTrue(
                entity_model.META_KEY_CLOSING_ENTRY_DATES in entity_model.meta
            )
            self.assertTrue(
                isinstance(
                    entity_model.meta[entity_model.META_KEY_CLOSING_ENTRY_DATES], list
                )
            )
            self.assertEqual(
                len(entity_model.meta[entity_model.META_KEY_CLOSING_ENTRY_DATES]), 0
            )

    def test_closing_entry_creation(self):
        for entity_model in self.ENTITY_MODEL_QUERYSET:
            start_year = self.START_DATE.year
            start_month = self.START_DATE.month
            while True:
                entity_model.close_books_for_month(year=start_year, month=start_month)
                if all(
                    [
                        self.START_DATE.year + 1 == start_year,
                        self.START_DATE.month == start_month,
                    ]
                ):
                    break
                elif start_month == 12:
                    start_month = 1
                    start_year += 1
                else:
                    start_month += 1

    # UI Tests....
    def test_ui_protected_views(self, test_date: date = None):
        """
        All Entity Model views must have user authenticated.
        If not, user must be redirected to login page.
        @param test_date: Optional test date. If None, will generate random date.
        """
        self.logout_client()

        for entity_model in self.ENTITY_MODEL_QUERYSET:
            for path, kwargs in self.ENTITY_URL_PATTERN.items():
                url_kwargs = dict()
                if 'entity_slug' in kwargs:
                    url_kwargs['entity_slug'] = entity_model.slug
                if 'year' in kwargs:
                    test_date = self.get_random_date()
                    url_kwargs['year'] = test_date.year
                if 'month' in kwargs:
                    url_kwargs['month'] = test_date.month
                if 'quarter' in kwargs:
                    url_kwargs['quarter'] = choice(range(1, 5))
                if 'day' in kwargs:
                    url_kwargs['day'] = test_date.day

                url = reverse(f'accounting:{path}', kwargs=url_kwargs)
                response = self.CLIENT.get(url, follow=False)
                redirect_url = urlparse(response.url)
                redirect_path = redirect_url.path
                self.assertEqual(
                    response.status_code, 302, msg=f'{path} is not protected.'
                )
                self.assertEqual(
                    redirect_path,
                    '/ledger/auth/login/',
                    msg=f'{path} not redirecting to correct auth URL.',
                )

    def test_ui_entity_create(self):
        """
        Testing the creation of a number of entities.
        """
        self.login_client()

        # ENTITY-CREATE VIEW...
        entity_create_url = reverse('accounting:entity-create')
        response = self.CLIENT.get(entity_create_url, follow=False)

        # making sure user is logged in...
        if response.status_code == 302:
            response = self.CLIENT.get(entity_create_url)
            self.assertContains(
                response, status_code=200, text='New Entity Information'
            )
            self.assertContains(response, status_code=200, text='Populate Default CoA')
            self.assertContains(response, status_code=200, text='Activate All Accounts')
            self.assertContains(
                response, status_code=200, text='Fill With Sample Data?'
            )
            self.assertContains(response, text='Create Entity')

        # creating a number of entities...
        for ent_data in self.TEST_DATA:
            self.CLIENT.post(entity_create_url, data=ent_data, follow=True)

    def test_ui_entity_list(self):
        self.login_client()

        entity_list_url = reverse('accounting:entity-list')

        # ENTITY-LIST VIEW...
        with self.assertNumQueries(3):
            response = self.CLIENT.get(entity_list_url)

            # checks if it was able to render template...
            self.assertContains(response, status_code=200, text='My Entities')

            # checks if all entities where rendered...
            for ent_data in self.TEST_DATA:
                self.assertContains(response, status_code=200, text=ent_data['name'])

            # checks if all entities have proper anchor tags to dashboard and update views...
            entity_qs = response.context['entities']
            for entity_model in entity_qs:
                # checks if entity shows up in the list...
                self.assertContains(
                    response,
                    status_code=200,
                    text=entity_model.name,
                    msg_prefix=f'Entity {entity_model.name} not in the view!',
                )

                # checks if there is a button with a link to the dashboard...
                self.assertContains(
                    response,
                    status_code=200,
                    msg_prefix=f'There is no Dashboard link button for {entity_model.name}',
                    text=entity_list_url,
                )
                # checks if there is a button with a link to the delete view...
                self.assertContains(
                    response,
                    status_code=200,
                    text=reverse(
                        'accounting:entity-delete',
                        kwargs={'entity_slug': entity_model.slug},
                    ),
                )  # ENTITY-LIST VIEW...

    def test_ui_entity_update(self):

        self.login_client()
        self.create_entity_models()
        entity_list_url = reverse('accounting:entity-list')
        an_entity: EntityModel = choice(self.ENTITY_MODEL_QUERYSET)

        # ENTITY-UPDATE VIEW...
        entity_update_url = reverse(
            'accounting:entity-update', kwargs={'entity_slug': an_entity.slug}
        )
        response = self.CLIENT.get(entity_update_url)

        ent_data = response.context['form'].initial
        ent_data['name'] = 'New Cool Name LLC'
        ent_data = {k: v for k, v in ent_data.items() if v}
        response = self.CLIENT.post(entity_update_url, data=ent_data)

        # redirects to entity list
        self.assertRedirects(response, expected_url=entity_list_url)

        response = self.CLIENT.get(entity_list_url)
        # checks if updated entity is in list...
        self.assertContains(response, status_code=200, text=ent_data['name'])

    def test_ui_entity_detail(self):

        self.login_client()
        entity_model: EntityModel = choice(self.ENTITY_MODEL_QUERYSET)

        # ENTITY-DETAIL VIEW...
        # this will redirect to entity-detail-year...
        entity_detail_url = reverse(
            'accounting:entity-dashboard',
            kwargs={'entity_slug': entity_model.slug},
        )
        response = self.CLIENT.get(entity_detail_url)

        local_dt = get_localdate()
        entity_month_detail_url = reverse(
            'accounting:entity-dashboard-year',
            kwargs={
                'entity_slug': entity_model.slug,
                'year': local_dt.year,
            },
        )
        self.assertRedirects(response, entity_month_detail_url)

        # same as before, but this time the session must not be updated because user has not suited entities...
        response = self.CLIENT.get(entity_month_detail_url)
        self.assertContains(response, text=entity_model.name)
        self.assertContains(response, text='Dashboard')
        self.assertTrue(response.context['bills'].count() >= 0)
        self.assertTrue(response.context['invoices'].count() >= 0)

    def test_ui_delete_entity(self):
        self.login_client()
        entity_model = choice(self.ENTITY_MODEL_QUERYSET)
        # ENTITY-DELETE VIEW...
        entity_delete_url = reverse(
            'accounting:entity-delete', kwargs={'entity_slug': entity_model.slug}
        )
        response = self.CLIENT.get(entity_delete_url)
        self.assertContains(response, status_code=200, text=entity_model.slug)
        self.assertContains(
            response, status_code=200, text='Are you sure you want to delete'
        )
        self.assertContains(response, status_code=200, text=entity_delete_url)

        # this is a complex operation that requires several queries...
        response = self.CLIENT.post(
            entity_delete_url, data={'slug': entity_model.slug}, follow=False
        )

        # checks that user is redirected to home after entity is deleted...
        home_url = reverse('accounting:home')
        self.assertRedirects(response, home_url)

        # checks that entity no longer shows in entity list...
        home_url = reverse('accounting:home')
        response = self.CLIENT.get(home_url)
        self.assertNotContains(response, text=entity_model.slug)
