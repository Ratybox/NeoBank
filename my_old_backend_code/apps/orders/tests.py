from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from decimal import Decimal
import uuid

from .models import Order
from apps.products.models import Product

User = get_user_model()


class OrderAPITestCase(APITestCase):
    """Test cases for Orders API"""
    
    def setUp(self):
        """Set up test data"""
        # Create test users
        self.buyer = User.objects.create_user(
            username='testbuyer',
            email='buyer@test.com',
            user_type='buyer',
            password='testpass123'
        )
        
        self.seller = User.objects.create_user(
            username='testseller',
            email='seller@test.com',
            user_type='seller',
            password='testpass123'
        )
        
        # Create test product
        self.product = Product.objects.create(
            seller=self.seller,
            name='Test Product',
            description='Test Description',
            base_price=Decimal('100.00')
        )
        
        # Create test order
        self.order = Order.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
            price_paid=Decimal('100.00'),
            method_of_payment='card_bank',
            type_of_payment='normal'
        )
        
        self.client = APIClient()
    
    def test_create_order_as_buyer(self):
        """Test order creation by buyer"""
        self.client.force_authenticate(user=self.buyer)
        
        data = {
            'product_id': self.product.id,
            'price_payed': '150.00',
            'method_of_payment': 'card_bank',
            'type_of_payment': 'normal'
        }
        
        url = reverse('orders:order-create')
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 2)
        
        # Check order details
        new_order = Order.objects.latest('date_created')
        self.assertEqual(new_order.buyer, self.buyer)
        self.assertEqual(new_order.seller, self.seller)
        self.assertEqual(new_order.product, self.product)
        self.assertEqual(new_order.price_paid, Decimal('150.00'))
    
    def test_create_order_as_seller_fails(self):
        """Test that sellers cannot create orders"""
        self.client.force_authenticate(user=self.seller)
        
        data = {
            'product_id': self.product.id,
            'price_payed': '150.00',
            'method_of_payment': 'card_bank',
            'type_of_payment': 'normal'
        }
        
        url = reverse('orders:order-create')
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_buyer_orders_list(self):
        """Test buyer orders list endpoint"""
        self.client.force_authenticate(user=self.buyer)
        
        url = reverse('buyer-orders')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        order_data = response.data['results'][0]
        self.assertEqual(order_data['order_id'], str(self.order.id))
        self.assertIn('seller', order_data)
        self.assertNotIn('buyer', order_data)  # Buyer shouldn't see own info
    
    def test_seller_orders_list(self):
        """Test seller orders list endpoint"""
        self.client.force_authenticate(user=self.seller)
        
        url = reverse('seller-orders')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        order_data = response.data['results'][0]
        self.assertEqual(order_data['order_id'], str(self.order.id))
        self.assertIn('buyer', order_data)
        self.assertNotIn('seller', order_data)  # Seller shouldn't see own info
    
    def test_order_detail_as_buyer(self):
        """Test order detail retrieval as buyer"""
        self.client.force_authenticate(user=self.buyer)
        
        url = reverse('orders:order-detail-update', kwargs={'id': self.order.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['order_id'], str(self.order.id))
        self.assertIn('seller', response.data)
    
    def test_order_detail_as_seller(self):
        """Test order detail retrieval as seller"""
        self.client.force_authenticate(user=self.seller)
        
        url = reverse('orders:order-detail-update', kwargs={'id': self.order.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['order_id'], str(self.order.id))
        self.assertIn('buyer', response.data)
    
    def test_update_order_status_as_seller(self):
        """Test order status update by seller"""
        self.client.force_authenticate(user=self.seller)
        
        data = {
            'status': 'shipped',
            'delivery_company': 'Test Delivery',
            'ref_number': '123456',
            'other_info': 'Handle with care'
        }
        
        url = reverse('orders:order-detail-update', kwargs={'id': self.order.id})
        response = self.client.patch(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that order was updated
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'shipped')
        self.assertEqual(self.order.delivery_company, 'Test Delivery')
        self.assertEqual(self.order.ref_number, '123456')
        self.assertIsNotNone(self.order.date_shipped)
    
    def test_update_order_status_as_buyer_fails(self):
        """Test that buyers cannot update order status"""
        self.client.force_authenticate(user=self.buyer)
        
        data = {
            'status': 'shipped',
            'delivery_company': 'Test Delivery'
        }
        
        url = reverse('orders:order-detail-update', kwargs={'id': self.order.id})
        response = self.client.patch(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_invalid_status_transition(self):
        """Test invalid status transition"""
        self.client.force_authenticate(user=self.seller)
        
        data = {
            'status': 'delivered'  # Cannot go directly from 'paid' to 'delivered'
        }
        
        url = reverse('orders:order-detail-update', kwargs={'id': self.order.id})
        response = self.client.patch(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_confirm_order_as_buyer(self):
        """Test order confirmation by buyer"""
        # First, ship the order
        self.order.status = 'delivered'
        self.order.save()
        
        self.client.force_authenticate(user=self.buyer)
        
        url = reverse('orders:order-confirm', kwargs={'order_id': self.order.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['confirmed'])
        
        # Check that order was confirmed
        self.order.refresh_from_db()
        self.assertTrue(self.order.is_confirmed_by_buyer)
        self.assertIsNotNone(self.order.date_confirmed)
    
    def test_confirm_order_as_seller_fails(self):
        """Test that sellers cannot confirm orders"""
        self.order.status = 'delivered'
        self.order.save()
        
        self.client.force_authenticate(user=self.seller)
        
        url = reverse('orders:order-confirm', kwargs={'order_id': self.order.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_unauthorized_access(self):
        """Test that unauthenticated users cannot access endpoints"""
        # Test order creation
        url = reverse('orders:order-create')
        response = self.client.post(url, {})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # Test buyer orders
        url = reverse('buyer-orders')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # Test seller orders
        url = reverse('seller-orders')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class OrderModelTestCase(TestCase):
    """Test cases for Order model"""
    
    def setUp(self):
        """Set up test data"""
        self.buyer = User.objects.create_user(
            username='testbuyer',
            email='buyer@test.com',
            user_type='buyer'
        )
        
        self.seller = User.objects.create_user(
            username='testseller',
            email='seller@test.com',
            user_type='seller'
        )
        
        self.product = Product.objects.create(
            seller=self.seller,
            name='Test Product',
            description='Test Description',
            base_price=Decimal('100.00')
        )
    
    def test_order_creation(self):
        """Test order creation"""
        order = Order.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
            price_paid=Decimal('100.00'),
            method_of_payment='card_bank'
        )
        
        self.assertEqual(order.status, 'paid')  # Default status
        self.assertEqual(order.buyer, self.buyer)
        self.assertEqual(order.seller, self.seller)
        self.assertEqual(order.product, self.product)
        self.assertIsNotNone(order.date_created)
    
    def test_order_status_transitions(self):
        """Test order status transition methods"""
        order = Order.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
            price_paid=Decimal('100.00')
        )
        
        # Test shipping
        self.assertTrue(order.can_be_shipped)
        order.ship_order(delivery_company='Test Delivery', ref_number='123')
        self.assertEqual(order.status, 'shipped')
        self.assertEqual(order.delivery_company, 'Test Delivery')
        self.assertIsNotNone(order.date_shipped)
        
        # Test delivery
        self.assertTrue(order.can_be_delivered)
        order.mark_delivered()
        self.assertEqual(order.status, 'delivered')
        self.assertIsNotNone(order.date_delivered)
        
        # Test confirmation
        self.assertTrue(order.can_be_confirmed)
        order.confirm_receipt()
        self.assertTrue(order.is_confirmed_by_buyer)
        self.assertIsNotNone(order.date_confirmed)
    
    def test_order_string_representation(self):
        """Test order string representation"""
        order = Order.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
            price_paid=Decimal('100.00')
        )
        
        expected = f"Order {str(order.id)[:8]} - {self.buyer.username} - {self.product.name}"
        self.assertEqual(str(order), expected)
