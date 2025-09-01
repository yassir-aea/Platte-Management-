from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('stock', '0003_pallet_current_location'),
    ]

    operations = [
        migrations.CreateModel(
            name='ProductionBatch',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('batch_number', models.CharField(max_length=100, unique=True)),
                ('production_date', models.DateField()),
                ('compressive_strength', models.DecimalField(decimal_places=2, help_text='in MPa (e.g., 25.50)', max_digits=6)),
                ('water_absorption', models.DecimalField(decimal_places=2, help_text='as a percentage (e.g., 8.25)', max_digits=5)),
                ('notes', models.TextField(blank=True, null=True)),
                ('product', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='batches', to='stock.product')),
            ],
        ),
        migrations.RemoveField(
            model_name='palletitem',
            name='batch_number',
        ),
        migrations.AddField(
            model_name='palletitem',
            name='batch',
            field=models.ForeignKey(default=1, on_delete=django.db.models.deletion.PROTECT, related_name='pallet_items', to='stock.productionbatch'),
            preserve_default=False,
        ),
        migrations.AlterUniqueTogether(
            name='palletitem',
            unique_together={('pallet', 'product', 'batch')},
        ),
    ] 