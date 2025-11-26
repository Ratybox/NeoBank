from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import User
from .serializers import SellerRegistrationSerializer


class SellerRegistrationTest(APITestCase):
    """Test seller registration with username requirements"""
    
    def setUp(self):
        self.registration_url = reverse('users:seller_register')  # Fixed URL name
        self.valid_data = {
            'username': 'test_seller123',
            'email': 'test@example.com',
            'phone': '+966501234567',
            'full_name': 'Test Seller',
            'business_name': 'Test Business'
        }
    
    def test_seller_registration_with_valid_latin_username(self):
        """Test successful registration with valid Latin username"""
        response = self.client.post(self.registration_url, self.valid_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['username'], 'test_seller123')
        
        # Check user was created
        user = User.objects.get(username='test_seller123')
        self.assertEqual(user.user_type, 'seller')
        self.assertEqual(user.email, 'test@example.com')
    
    def test_seller_registration_with_arabic_username_fails(self):
        """Test that Arabic characters in username are rejected"""
        data = self.valid_data.copy()
        data['username'] = 'بائع_اختبار'
        
        response = self.client.post(self.registration_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
        self.assertIn('Latin characters', str(response.data['username']))
    
    def test_seller_registration_with_mixed_arabic_latin_username_fails(self):
        """Test that mixed Arabic/Latin characters in username are rejected"""
        data = self.valid_data.copy()
        data['username'] = 'seller_بائع123'
        
        response = self.client.post(self.registration_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
    
    def test_seller_registration_without_username_fails(self):
        """Test that registration without username fails"""
        data = self.valid_data.copy()
        del data['username']
        
        response = self.client.post(self.registration_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
    
    def test_seller_registration_with_empty_username_fails(self):
        """Test that empty username fails"""
        data = self.valid_data.copy()
        data['username'] = ''
        
        response = self.client.post(self.registration_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
    
    def test_seller_registration_with_duplicate_username_fails(self):
        """Test that duplicate username fails"""
        # Create first user
        User.objects.create_seller(
            username='duplicate_user',
            email='first@example.com',
            phone='+966501234568'
        )
        
        # Try to create second user with same username
        data = self.valid_data.copy()
        data['username'] = 'duplicate_user'
        data['email'] = 'second@example.com'
        
        response = self.client.post(self.registration_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)
        self.assertIn('already taken', str(response.data['username']))
    
    def test_seller_registration_with_special_characters_allowed(self):
        """Test that allowed special characters work"""
        allowed_usernames = [
            'user.name',
            'user_name',
            'user-name',
            'user123',
            'User123',
            'user.name_123-test'
        ]
        
        for i, username in enumerate(allowed_usernames):
            data = self.valid_data.copy()
            data['username'] = username
            data['email'] = f'test{i}@example.com'
            data['phone'] = f'+96650123456{i}'
            
            response = self.client.post(self.registration_url, data)
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, 
                           f"Username '{username}' should be allowed")
    
    def test_seller_registration_with_disallowed_special_characters_fails(self):
        """Test that disallowed special characters fail"""
        disallowed_usernames = [
            'user@name',
            'user#name',
            'user$name',
            'user%name',
            'user&name',
            'user*name',
            'user+name',
            'user=name',
            'user name',  # space
            'user/name'
        ]
        
        for username in disallowed_usernames:
            data = self.valid_data.copy()
            data['username'] = username
            
            response = self.client.post(self.registration_url, data)
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST,
                           f"Username '{username}' should be rejected")
            self.assertIn('username', response.data)


class SellerRegistrationSerializerTest(TestCase):
    """Test SellerRegistrationSerializer directly"""
    
    def test_validate_username_with_latin_characters(self):
        """Test username validation with valid Latin characters"""
        serializer = SellerRegistrationSerializer()
        valid_usernames = ['test123', 'user_name', 'user.name', 'user-name']
        
        for username in valid_usernames:
            result = serializer.validate_username(username)
            self.assertEqual(result, username)
    
    def test_validate_username_with_arabic_characters_fails(self):
        """Test username validation fails with Arabic characters"""
        from rest_framework import serializers
        
        serializer = SellerRegistrationSerializer()
        arabic_usernames = ['بائع', 'seller_بائع', 'بائع123']
        
        for username in arabic_usernames:
            with self.assertRaises(serializers.ValidationError):
                serializer.validate_username(username)
