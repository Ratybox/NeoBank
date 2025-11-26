from django.core.management.base import BaseCommand
from apps.products.models import Product, ProductLink
from apps.orders.models import Order


class Command(BaseCommand):
    help = 'Corriger les statistiques des produits et des liens de produits basées sur les commandes confirmées'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Afficher les corrections sans les appliquer',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('Mode DRY RUN - Aucune modification ne sera apportée'))
        
        # Corriger les statistiques des produits
        self.stdout.write('Correction des statistiques des produits...')
        products_corrected = 0
        
        for product in Product.objects.all():
            confirmed_orders = product.orders.filter(status='confirmed')
            old_sales = product.total_sales
            old_revenue = product.total_revenue
            
            new_sales = confirmed_orders.count()
            new_revenue = sum(order.price_paid for order in confirmed_orders)
            
            if old_sales != new_sales or old_revenue != new_revenue:
                self.stdout.write(
                    f'Produit "{product.name}" (ID: {product.id}): '
                    f'Ventes {old_sales} -> {new_sales}, '
                    f'Revenue {old_revenue} -> {new_revenue}'
                )
                
                if not dry_run:
                    product.recalculate_stats()
                
                products_corrected += 1
        
        # Corriger les statistiques des liens de produits
        self.stdout.write('Correction des statistiques des liens de produits...')
        links_corrected = 0
        
        for link in ProductLink.objects.all():
            confirmed_orders = link.orders.filter(status='confirmed')
            old_conversions = link.conversion_count
            old_revenue = link.total_revenue
            
            new_conversions = confirmed_orders.count()
            new_revenue = sum(order.price_paid for order in confirmed_orders)
            
            if old_conversions != new_conversions or old_revenue != new_revenue:
                self.stdout.write(
                    f'Lien "{link.link_code}" (Produit: {link.product.name}): '
                    f'Conversions {old_conversions} -> {new_conversions}, '
                    f'Revenue {old_revenue} -> {new_revenue}'
                )
                
                if not dry_run:
                    link.recalculate_stats()
                
                links_corrected += 1
        
        # Résumé
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f'DRY RUN terminé: {products_corrected} produits et {links_corrected} liens auraient été corrigés'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Correction terminée: {products_corrected} produits et {links_corrected} liens corrigés'
                )
            ) 