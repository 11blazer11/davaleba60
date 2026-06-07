from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.urls import reverse

User = get_user_model()


class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse("token_obtain_pair")
        
        self.test_user = User.objects.create_user(
            email='testuser@example.com',
            username='testuser',
            password='TestPassword123!',
            phone_number='+995599999999'
        )

    def test_login_with_correct_credentials(self):
        response = self.client.post(self.login_url, {'email': 'testuser@example.com','password': 'TestPassword123!'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertIn('access', response.data)
        
        self.assertIn('refresh', response.data)


    def test_login_with_incorrect_password(self):
        response = self.client.post(self.login_url, {
            'email': 'testuser@example.com',
            'password': 'WrongPassword123!'
        })
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        self.assertIn('detail', response.data)

    def test_login_with_empty_email(self):
        response = self.client.post(self.login_url, {
            'email': '',
            'password': 'TestPassword123!'
        })
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        self.assertIn('email', response.data)

class ProtectedEndpointTestCase(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse("token_obtain_pair")
        self.user_list_url = reverse("user-list")
        
        self.test_user = User.objects.create_user(
            email='testuser@example.com',
            username='testuser',
            password='TestPassword123!',
            phone_number='+995599999999'
        )

    def test_access_protected_endpoint_without_token(self):
        response = self.client.get(self.user_list_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        self.assertIn('detail', response.data)

    def test_access_protected_endpoint_with_valid_token(self):
        login_response = self.client.post(self.login_url, {
            'email': 'testuser@example.com',
            'password': 'TestPassword123!'
        })
        
        access_token = login_response.data['access']
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        response = self.client.get(self.user_list_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_authenticated_user_can_view_data(self):
        login_response = self.client.post(self.login_url, {
            'email': 'testuser@example.com',
            'password': 'TestPassword123!'
        })
        
        access_token = login_response.data['access']
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        response = self.client.get(self.user_list_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        user_data = response.data[0]
        self.assertIn('id', user_data)
        self.assertIn('email', user_data)
        self.assertIn('username', user_data)

