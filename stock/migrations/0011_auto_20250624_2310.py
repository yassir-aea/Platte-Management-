from django.db import migrations

def create_default_site(apps, schema_editor):
    Site = apps.get_model('sites', 'Site')
    db_alias = schema_editor.connection.alias
    if not Site.objects.using(db_alias).filter(pk=1).exists():
        Site.objects.using(db_alias).create(pk=1, domain='example.com', name='example.com')

class Migration(migrations.Migration):

    dependencies = [
        ('stock', '0010_auto_20250624_2210'),
        ('sites', '0002_alter_domain_unique'),  # Add dependency on sites
    ]

    operations = [
        migrations.RunPython(create_default_site),
    ] 