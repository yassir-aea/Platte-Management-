import random
from datetime import timedelta, date
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from faker import Faker
from stock.models import Category, Product, Pallet, PalletItem, Location, PalletMovement, ProductionBatch

class Command(BaseCommand):
    help = 'Seeds the database with fake data for a brick manufacturing company including quality control data'

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting old data...")
        models = [PalletMovement, PalletItem, Pallet, ProductionBatch, Product, Category, Location]
        for m in models:
            m.objects.all().delete()

        self.stdout.write("Creating new data for brick factory...")
        fake = Faker('fr_FR') # Use French data for realism

        # Create admin user if it doesn't exist
        try:
            user = User.objects.get(username='admin')
        except User.DoesNotExist:
            user = User.objects.create_superuser('admin', 'admin@example.com', 'P@ssword2020')

        # Create Locations
        location_names = ["Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Agadir"]
        locations = []
        for name in location_names:
            location = Location.objects.create(name=name, description=f"Site de {name}")
            locations.append(location)
        
        # Create Categories and Products for a brick factory
        brick_data = {
            "Briques Rouges": [("Brique Standard (22x10x5)", "BR-ST-22105"), ("Brique Perforée (22x10x7)", "BR-PE-22107")],
            "Blocs de Béton": [("Parpaing (20x20x50)", "BB-PA-202050"), ("Hourdis (16x20x50)", "BB-HO-162050")],
            "Pavés": [("Pavé Autobloquant Gris", "PV-AU-GR"), ("Pavé Drainant Rouge", "PV-DR-RO")],
            "Briques Réfractaires": [("Brique Réfractaire Haute Densité", "BRF-HD-STD")],
        }
        
        products = []
        for cat_name, prod_list in brick_data.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            for prod_name, sku in prod_list:
                product = Product.objects.create(
                    name=prod_name,
                    sku=sku,
                    category=category,
                    weight=round(random.uniform(2.5, 25.0), 2), # Weight in Kg
                    volume=round(random.uniform(0.001, 0.02), 3) # Volume in m³
                )
                products.append(product)

        # Create ProductionBatches with quality control data
        batches = []
        for product in products:
            # Create 3-5 batches per product
            for batch_num in range(random.randint(3, 5)):
                batch_number = f"LOT-{product.sku}-{fake.date_this_year().strftime('%Y%m%d')}-{batch_num:02d}"
                
                # Generate realistic quality control data based on product type
                if "Réfractaire" in product.name:
                    # Refractory bricks have higher strength, lower absorption
                    strength = round(random.uniform(35.0, 50.0), 2)
                    absorption = round(random.uniform(3.0, 8.0), 2)
                elif "Pavé" in product.name:
                    # Pavers have high strength
                    strength = round(random.uniform(40.0, 60.0), 2)
                    absorption = round(random.uniform(5.0, 10.0), 2)
                else:
                    # Regular bricks
                    strength = round(random.uniform(15.0, 35.0), 2)
                    absorption = round(random.uniform(8.0, 15.0), 2)
                
                batch = ProductionBatch.objects.create(
                    product=product,
                    batch_number=batch_number,
                    production_date=fake.date_this_year(),
                    compressive_strength=strength,
                    water_absorption=absorption,
                    notes=fake.sentence() if random.choice([True, False]) else ""
                )
                batches.append(batch)

        # Create Pallets and their items/movements
        for i in range(150):
            pallet_number = f"PAL{20250000 + i}"
            
            # Make most pallets be in the main warehouse (Casablanca)
            pallet_location = random.choices(locations, weights=[60, 10, 10, 5, 10, 5], k=1)[0]
            pallet_status = 'in_stock' if pallet_location.name == "Casablanca" else random.choice(['in_transit', 'in_stock'])

            pallet = Pallet.objects.create(
                pallet_number=pallet_number,
                status=pallet_status,
                current_location=pallet_location
            )

            # Create pallet items using ProductionBatch objects
            used_product_batches = []
            for _ in range(random.randint(1, 2)): # Pallets usually hold one type of brick
                # Choose a random batch (which includes the product)
                batch = random.choice(batches)
                if batch not in used_product_batches:
                    PalletItem.objects.create(
                        pallet=pallet,
                        product=batch.product,
                        quantity=random.randint(200, 500), # Bricks per pallet
                        batch=batch
                    )
                    used_product_batches.append(batch)

            # Create multiple, sequential movements for each pallet
            movement_count = random.randint(1, 5)
            # Start from a random location that is NOT the final destination
            available_start_locs = [l for l in locations if l != pallet_location]
            if not available_start_locs: # Handle case where there's only one location
                available_start_locs = locations
            current_loc = random.choice(available_start_locs)
            
            # The final location is the one stored on the pallet model
            final_loc = pallet_location
            
            # Create a logical path of movements
            movement_path = [current_loc]
            
            # Build a path of movements, avoiding illogical jumps
            temp_locations = list(locations)
            while len(movement_path) < movement_count:
                # Ensure next location isn't the same as the current one
                next_loc_options = [l for l in temp_locations if l != movement_path[-1]]
                if not next_loc_options: # Break if no other options
                    break
                next_loc = random.choice(next_loc_options)
                movement_path.append(next_loc)

            # Ensure the last step in the path leads to the pallet's final destination
            if movement_path[-1] != final_loc:
                 movement_path.append(final_loc)
            
            # Create the movements in the database with sequential timestamps
            current_timestamp = fake.date_time_between(start_date='-30d', end_date='-2d') # Start in the past

            for j in range(len(movement_path) - 1):
                from_loc = movement_path[j]
                to_loc = movement_path[j+1]
                
                # Increment timestamp for the next movement to ensure order
                current_timestamp += timedelta(days=random.randint(0, 1), hours=random.randint(1, 12), minutes=random.randint(1, 59))
                
                PalletMovement.objects.create(
                    pallet=pallet,
                    from_location=from_loc,
                    to_location=to_loc,
                    user=user,
                    timestamp=current_timestamp
                )

        self.stdout.write(self.style.SUCCESS('Successfully seeded the database with brick factory data including quality control information.')) 