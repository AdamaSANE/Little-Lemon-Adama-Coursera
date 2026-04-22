from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, MenuItem, Booking, Order, Cart


class MenuItemTestCase(TestCase):
    """Tests pour les endpoints du menu"""
    
    def setUp(self):
        """Initialiser les données de test"""
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='test@1234')
        self.category = Category.objects.create(title='Desserts')
        self.menu_item = MenuItem.objects.create(
            title='Cheesecake',
            price=8.99,
            category=self.category,
            description='Délicieux cheesecake'
        )
    
    def test_get_menu_items(self):
        """Tester la récupération de tous les articles du menu"""
        response = self.client.get('/api/menu-items/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_get_single_menu_item(self):
        """Tester la récupération d'un article du menu par ID"""
        response = self.client.get(f'/api/menu-items/{self.menu_item.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Cheesecake')


class BookingTestCase(TestCase):
    """Tests pour les réservations"""
    
    def setUp(self):
        """Initialiser les données de test"""
        self.client = APIClient()
        self.booking = Booking.objects.create(
            first_name='Jean',
            reservation_date='2026-05-01',
            reservation_slot=10
        )
    
    def test_get_bookings(self):
        """Tester la récupération des réservations"""
        response = self.client.get('/api/bookings')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_get_bookings_by_date(self):
        """Tester la récupération des réservations par date"""
        response = self.client.get('/api/bookings?date=2026-05-01')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class CartTestCase(TestCase):
    """Tests pour le panier d'achat"""
    
    def setUp(self):
        """Initialiser les données de test"""
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='test@1234')
        self.category = Category.objects.create(title='Plats')
        self.menu_item = MenuItem.objects.create(
            title='Pizza',
            price=12.99,
            category=self.category
        )
        self.client.force_authenticate(user=self.user)
    
    def test_add_to_cart(self):
        """Tester l'ajout d'un article au panier"""
        data = {
            'menuitem': self.menu_item.id,
            'quantity': 2
        }
        response = self.client.post('/api/cart/menu-items/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_get_cart(self):
        """Tester la récupération du panier"""
        response = self.client.get('/api/cart/menu-items/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class OrderTestCase(TestCase):
    """Tests pour les commandes"""
    
    def setUp(self):
        """Initialiser les données de test"""
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='test@1234')
        self.client.force_authenticate(user=self.user)
    
    def test_get_orders(self):
        """Tester la récupération des commandes"""
        response = self.client.get('/api/orders')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_order(self):
        """Tester la création d'une commande"""
        data = {'total': 25.98}
        response = self.client.post('/api/orders', data)
        # Status 200+ expected
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])
