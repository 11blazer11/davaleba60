from django.test import TestCase
from django.db import IntegrityError
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.urls import reverse
from products.models import Product

User = get_user_model()


class ProductModelTestCase(TestCase):

    def test_product_creation_successful(self):
        product = Product.objects.create(
            name='Test Product',
            description='This is a test product',
            price=99.99,
            currency='GEL'
        )
        
        self.assertIsNotNone(product.id)
        
        self.assertTrue(Product.objects.filter(id=product.id).exists())

    def test_product_fields_stored_correctly(self):
        product = Product.objects.create(
            name='Test Product',
            description='This is a test product',
            price=99.99,
            currency='USD'
        )
        
        saved_product = Product.objects.get(id=product.id)
        
        self.assertEqual(saved_product.name, 'Test Product')
        
        self.assertEqual(saved_product.price, 99.99)
        
        self.assertEqual(saved_product.currency, 'USD')

    def test_currency_default_value_is_gel(self):
        product = Product.objects.create(
            name='Test Product',
            description='This is a test product',
            price=99.99
        )
        
        self.assertEqual(product.currency, 'GEL')

    def test_duplicate_product_names_not_allowed(self):
        Product.objects.create(
            name='Duplicate Product',
            description='First product',
            price=50.00
        )
        
        try:
            Product.objects.create(
                name='Duplicate Product',
                description='Second product',
                price=100.00
            )
            self.fail("Expected IntegrityError for duplicate product name")
        except IntegrityError:
            pass


class ProductAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.products_url = reverse('product-list')
        
        self.test_user = User.objects.create_user(
            email='testuser@example.com',
            username='testuser',
            password='TestPassword123!',
            phone_number='+995599999999'
        )
        
        self.token_url = reverse('token_obtain_pair')

        login_response = self.client.post(self.token_url, {
            'email': 'testuser@example.com',
            'password': 'TestPassword123!'
        })

        self.access_token = login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')

    def test_authenticated_user_can_view_products_list(self):
        response = self.client.get(self.products_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_product_with_valid_data(self):
        data = {
            'name': 'New Product',
            'description': 'Product description',
            'price': 49.99,
            'currency': 'GEL'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_product_with_empty_name(self):
        data = {
            'name': '',
            'description': 'Product description',
            'price': 49.99,
            'currency': 'GEL'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)

    def test_create_product_with_empty_price(self):
        data = {
            'name': 'New Product',
            'description': 'Product description',
            'price': '',
            'currency': 'GEL'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('price', response.data)

    def test_created_product_saved_in_database(self):
        data = {
            'name': 'Saved Product',
            'description': 'Product description',
            'price': 75.50,
            'currency': 'USD'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Product.objects.filter(name='Saved Product').exists())
        
        product = Product.objects.get(name='Saved Product')
        self.assertEqual(product.price, 75.50)
        self.assertEqual(product.currency, 'USD')


class PermissionTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.products_url = reverse('product-list')
        self.token_url = reverse('token_obtain_pair')
        
        self.test_user = User.objects.create_user(
            email='testuser@example.com',
            username='testuser',
            password='TestPassword123!',
            phone_number='+995599999999'
        )

    def test_unauthenticated_user_cannot_create_product(self):
        data = {
            'name': 'Unauthorized Product',
            'description': 'Product description',
            'price': 49.99,
            'currency': 'GEL'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_create_product(self):
        login_response = self.client.post(self.token_url, {
            'email': 'testuser@example.com',
            'password': 'TestPassword123!'
        })
        
        access_token = login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        data = {
            'name': 'Authorized Product',
            'description': 'Product description',
            'price': 49.99,
            'currency': 'GEL'
        }
        
        response = self.client.post(self.products_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_protected_endpoint_blocked_without_token(self):
        response = self.client.get(self.products_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class IntegrationTestCase(TestCase):

    def test_user_registration_login_create_and_retrieve_product(self):
        client = APIClient()
        token_url = reverse('token_obtain_pair')
        products_url = reverse('product-list')
        register_url = reverse('register-list')
        
        register_data = {
            'email': 'newuser@example.com',
            'username': 'newuser',
            'password': 'NewUserPassword123!',
            'password2': 'NewUserPassword123!',
            'phone_number': '+995599999999',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        register_response = client.post(register_url, register_data)
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
        

        login_response = client.post(token_url, {
            'email': 'newuser@example.com',
            'password': 'NewUserPassword123!'
        })
        
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        

        access_token = login_response.data['access']
        self.assertIsNotNone(access_token)
        

        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        product_data = {
            'name': 'Integration Test Product',
            'description': 'Product created during integration test',
            'price': 99.99,
            'currency': 'GEL'
        }
        
        create_response = client.post(products_url, product_data)
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        

        list_response = client.get(products_url)
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        

        products = list_response.data
        product_names = [product['name'] for product in products]
        
        self.assertIn('Integration Test Product', product_names)
