
from django.apps import AppConfig

class MarketplaceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'marketplace'
    verbose_name = 'Marketplace'
    
    def ready(self):
        # Importer les signals pour qu'ils soient actifs
        import marketplace.signals
