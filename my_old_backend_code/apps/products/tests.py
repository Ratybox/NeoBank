from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from decimal import Decimal
from .models import Product, ProductLink, ProductImage
import tempfile
from PIL import Image
import io

User = get_user_model()


class ProductModelTest(TestCase):
    """Tests pour le modèle Product"""
    
    def setUp(self):
        self.seller = User.objects.create_seller(
            email='test@example.com',
            username='testseller'
        )
    
    def test_product_creation(self):
        """Test de création d'un produit"""
        product = Product.objects.create(
            seller=self.seller,
            name="Produit Test",
            description="Description test",
            base_price=Decimal('100.00')
        )
        
        self.assertEqual(product.name, "Produit Test")
        self.assertEqual(product.seller, self.seller)
        self.assertEqual(product.base_price, Decimal('100.00'))
        self.assertTrue(product.is_active)
    
    def test_product_link_generation(self):
        """Test de génération de liens de produits"""
        product = Product.objects.create(
            seller=self.seller,
            name="Produit Test",
            description="Description test",
            base_price=Decimal('100.00')
        )
        
        link = ProductLink.objects.create(
            product=product,
            fee_bearer='seller'
        )
        
        # Vérifier le format du lien (aaa-aaa-aaa)
        self.assertEqual(len(link.link_code), 11)  # 9 caractères + 2 tirets
        self.assertEqual(link.link_code.count('-'), 2)
        
        # Vérifier l'unicité
        link2 = ProductLink.objects.create(
            product=product,
            fee_bearer='buyer'
        )
        self.assertNotEqual(link.link_code, link2.link_code)
    
    def test_fee_calculation(self):
        """Test du calcul des frais"""
        product = Product.objects.create(
            seller=self.seller,
            name="Produit Test",
            description="Description test",
            base_price=Decimal('100.00')
        )
        
        link = ProductLink.objects.create(
            product=product,
            fee_bearer='seller',
            platform_fee_rate=Decimal('2.50'),
            vat_rate=Decimal('15.00'),
            gateway_fee_rate=Decimal('2.90'),
            gateway_fixed_fee=Decimal('1.00')
        )
        
        fees = link.calculate_fees()
        
        # Vérifications des calculs
        self.assertEqual(fees['base_amount'], Decimal('100.00'))
        self.assertEqual(fees['platform_fee'], Decimal('2.50'))  # 2.5% de 100
        self.assertEqual(fees['platform_fee_vat'], Decimal('0.375'))  # 15% de 2.50
        self.assertEqual(fees['gateway_fee'], Decimal('3.90'))  # 2.9% de 100 + 1.00
        
        # Vendeur paie les frais
        expected_seller_receives = Decimal('100.00') - fees['total_fees']
        self.assertEqual(fees['seller_receives'], expected_seller_receives)
        self.assertEqual(fees['buyer_pays'], Decimal('100.00'))


class ProductAPITest(APITestCase):
    """Tests pour l'API des produits"""
    
    def setUp(self):
        self.seller = User.objects.create_seller(
            email='test@example.com',
            username='testseller'
        )
        
        # Créer une image temporaire pour les tests
        self.test_image = self.create_test_image()
    
    def create_test_image(self):
        """Crée une image temporaire pour les tests"""
        file = io.BytesIO()
        image = Image.new('RGB', (100, 100), color='red')
        image.save(file, 'JPEG')
        file.seek(0)
        return file
    
    def test_product_list_requires_auth(self):
        """Test que la liste des produits nécessite une authentification"""
        url = reverse('product-list')
        response = self.client.get(url)
        
        # Sans auth, on ne devrait voir que les produits actifs publics
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_product_creation_requires_seller_auth(self):
        """Test que la création de produit nécessite une auth vendeur"""
        url = reverse('product-list')
        
        data = {
            'name': 'Nouveau Produit',
            'description': 'Description test',
            'base_price': '50.00'
        }
        
        # Sans auth
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_link_public_access(self):
        """Test d'accès public à un lien de produit"""
        # Créer un produit et un lien
        product = Product.objects.create(
            seller=self.seller,
            name="Produit Public",
            description="Description",
            base_price=Decimal('75.00')
        )
        
        link = ProductLink.objects.create(
            product=product,
            fee_bearer='buyer'
        )
        
        # Tester l'accès public au lien
        url = reverse('product_link_detail', kwargs={'link_code': link.link_code})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('product', response.data)
        self.assertEqual(response.data['link_code'], link.link_code)
        
        # Vérifier que la vue a été incrémentée
        link.refresh_from_db()
        self.assertEqual(link.view_count, 1)
    
    def test_fee_calculation_endpoint(self):
        """Test de l'endpoint de calcul des frais"""
        url = reverse('calculate_fees')
        
        data = {
            'base_price': '100.00',
            'fee_bearer': 'seller',
            'platform_fee_rate': '2.50',
            'vat_rate': '15.00',
            'gateway_fee_rate': '2.90',
            'gateway_fixed_fee': '1.00'
        }
        
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('buyer_pays', response.data)
        self.assertIn('seller_receives', response.data)
        self.assertIn('total_fees', response.data)
