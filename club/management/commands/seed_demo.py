from decimal import Decimal

from django.core.management.base import BaseCommand
from club.models import Category, CatalogItem


class Command(BaseCommand):
    help = "Add demo categories and shop items."

    def handle(self, *args, **options):
        category_rows = [
            ("Memberships", None, "Ways to train with the club"),
            ("Gear", None, "Boxing equipment and club wear"),
            ("Gloves", "Gear", "Training and sparring gloves"),
            ("Club Wear", "Gear", "RAW BOXING CLUB clothing"),
            ("Protective Gear", "Gear", "Protective boxing equipment"),
            ("Accessories", "Gear", "Training accessories"),
        ]

        categories = {}

        for name, parent_name, description in category_rows:
            parent = categories.get(parent_name)
            category, _ = Category.objects.get_or_create(
                name=name,
                parent=parent,
                defaults={"description": description},
            )
            categories[name] = category

        # Memberships are purchasable, class bookings will use the schedule.
        items = [
            ("Monthly Club", "Memberships", "membership", 89, "", ""),
            ("Off-Peak Monthly", "Memberships", "membership", 69, "", ""),
            ("Ten-Session Pass", "Memberships", "membership", 150, "", ""),
            ("Training Gloves", "Gloves", "gear", 54, "Black", "S, M, L"),
            ("Bag Gloves", "Gloves", "gear", 39, "Red", "S, M, L"),
            ("Hand Wraps", "Gloves", "gear", 12, "Black", ""),
            ("Club Tee", "Club Wear", "gear", 28, "Black", "S, M, L, XL"),
            ("Club Hoodie", "Club Wear", "gear", 58, "Charcoal", "S, M, L, XL"),
            ("Training Shorts", "Club Wear", "gear", 35, "Black", "S, M, L, XL"),
            ("Mouthguard", "Protective Gear", "gear", 12, "Clear", ""),
            ("Head Guard", "Protective Gear", "gear", 48, "Black", "S, M, L"),
            ("Boxing Boots", "Protective Gear", "gear", 95, "Black", "38, 40, 42, 44"),
            ("Speed Rope", "Accessories", "gear", 19, "Black", ""),
            ("Club Water Bottle", "Accessories", "gear", 14, "Red", ""),
            ("Gym Towel", "Accessories", "gear", 18, "Black", ""),
            ("Hand Wraps Pro", "Accessories", "gear", 16, "Red", ""),
            ("Focus Mitts", "Accessories", "gear", 45, "Black", ""),
            ("Training Tape", "Accessories", "gear", 8, "White", ""),
            ("Punching Bag", "Accessories", "gear", 120, "Black", ""),
            ("Groin Guard", "Protective Gear", "gear", 28, "Black", "S, M, L"),
        ]

        for name, category_name, item_type, price, color, sizes in items:
            CatalogItem.objects.update_or_create(
                name=name,
                defaults={
                    "category": categories[category_name],
                    "item_type": item_type,
                    "description": f"{name} from the RAW BOXING CLUB demo shop.",
                    "price": Decimal(str(price)),
                    "image": "catalog/woman-boxer.png",
                    "color": color,
                    "sizes": sizes,
                    "stock": 0 if item_type == "membership" else 20,
                    "is_active": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("Seeded 6 categories and 20 shop items."))