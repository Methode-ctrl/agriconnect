from django.db import migrations

def delete_null_proprietaire(apps, schema_editor):
    Produit = apps.get_model('marketplace', 'Produit')
    Produit.objects.filter(proprietaire__isnull=True).delete()

class Migration(migrations.Migration):
    dependencies = [
        ('marketplace', '0010_alter_produit_proprietaire'),
    ]

    operations = [
        migrations.RunPython(delete_null_proprietaire),
    ]
