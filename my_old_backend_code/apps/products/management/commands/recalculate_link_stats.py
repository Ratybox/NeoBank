from django.core.management.base import BaseCommand
from django.db import transaction
from apps.products.models import ProductLink


class Command(BaseCommand):
    help = 'Recalculate all product link statistics based on real analytics and order data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--link-code',
            type=str,
            help='Recalculate stats for a specific link code only',
        )

    def handle(self, *args, **options):
        link_code = options.get('link_code')
        
        if link_code:
            try:
                link = ProductLink.objects.get(link_code=link_code)
                links = [link]
                self.stdout.write(f'Recalculating stats for link: {link_code}')
            except ProductLink.DoesNotExist:
                self.stderr.write(f'Link with code {link_code} not found')
                return
        else:
            links = ProductLink.objects.all()
            self.stdout.write(f'Recalculating stats for {links.count()} links...')

        updated_count = 0
        
        with transaction.atomic():
            for link in links:
                old_views = link.view_count
                old_clicks = link.click_count
                old_conversions = link.conversion_count
                old_revenue = link.total_revenue
                
                # Recalculate based on real data
                link.recalculate_stats()
                
                new_views = link.view_count
                new_clicks = link.click_count
                new_conversions = link.conversion_count
                new_revenue = link.total_revenue
                
                if (old_views != new_views or old_clicks != new_clicks or 
                    old_conversions != new_conversions or old_revenue != new_revenue):
                    updated_count += 1
                    self.stdout.write(
                        f'Updated {link.link_code}: '
                        f'Views: {old_views}→{new_views}, '
                        f'Clicks: {old_clicks}→{new_clicks}, '
                        f'Conversions: {old_conversions}→{new_conversions}, '
                        f'Revenue: {old_revenue}→{new_revenue}'
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully updated {updated_count} links out of {len(links)} total'
            )
        ) 