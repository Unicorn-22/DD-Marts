
import urllib.request
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from shop.models import Category, Restaurant, Food


RESTAURANTS = [
    {
        "name": "A2B - Adyar Ananda Bhavan",
        "location": "Adyar, Chennai",
        "rating": "4.5",
        "phone": "9876500001",
        "hours": "7:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=800",
        "menu": [
            ("Ghee Roast Dosa", 120, True),
            ("Mini Idli Sambar", 90, True),
            ("Veg Meals", 180, True),
        ],
    },
    {
        "name": "Sangeetha Veg Restaurant",
        "location": "Adyar, Chennai",
        "rating": "4.6",
        "phone": "9876500002",
        "hours": "7:00 AM - 10:30 PM",
        "image": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=800",
        "menu": [
            ("South Indian Meals", 160, True),
            ("Podi Idli", 100, True),
            ("Paneer Dosa", 150, True),
        ],
    },
    {
        "name": "Saravana Bhavan",
        "location": "T. Nagar, Chennai",
        "rating": "4.4",
        "phone": "9876500003",
        "hours": "7:00 AM - 10:30 PM",
        "image": "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=800",
        "menu": [
            ("Ghee Pongal", 110, True),
            ("Masala Dosa", 120, True),
            ("Poori Masala", 100, True),
        ],
    },
    {
        "name": "Dindigul Thalappakatti",
        "location": "Velachery, Chennai",
        "rating": "4.3",
        "phone": "9876500004",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=800",
        "menu": [
            ("Thalappakatti Chicken Biryani", 280, False),
            ("Mutton Biryani", 350, False),
            ("Chicken 65", 220, False),
        ],
    },
    {
        "name": "Zaitoon",
        "location": "OMR, Chennai",
        "rating": "4.3",
        "phone": "9876500005",
        "hours": "11:00 AM - 11:30 PM",
        "image": "https://images.unsplash.com/photo-1544025162-d76694265947?w=800",
        "menu": [
            ("Chicken Grill", 320, False),
            ("Chicken Fried Rice", 220, False),
            ("Butter Naan", 55, True),
        ],
    },
    {
        "name": "Buhari Hotel",
        "location": "Mount Road, Chennai",
        "rating": "4.2",
        "phone": "9876500006",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=800",
        "menu": [
            ("Chicken Biryani", 260, False),
            ("Chicken 65", 230, False),
            ("Egg Fried Rice", 180, False),
        ],
    },
    {
        "name": "Junior Kuppanna",
        "location": "Velachery, Chennai",
        "rating": "4.2",
        "phone": "9876500007",
        "hours": "11:00 AM - 10:30 PM",
        "image": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=800",
        "menu": [
            ("Kongu Chicken Biryani", 260, False),
            ("Mutton Chukka", 300, False),
            ("Parotta", 40, True),
        ],
    },
    {
        "name": "Salem RR Biryani",
        "location": "Anna Nagar, Chennai",
        "rating": "4.1",
        "phone": "9876500008",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1565083268600-0f4f6f3e1b7b?w=800",
        "menu": [
            ("Chicken Biryani", 240, False),
            ("Mutton Biryani", 320, False),
            ("Chicken Kebab", 210, False),
        ],
    },
    {
        "name": "SS Hyderabad Biryani",
        "location": "Porur, Chennai",
        "rating": "4.2",
        "phone": "9876500009",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1633945274405-b6c8069047b0?w=800",
        "menu": [
            ("Hyderabadi Chicken Biryani", 260, False),
            ("Paneer Biryani", 220, True),
            ("Chicken 65", 220, False),
        ],
    },
    {
        "name": "Anjappar Chettinad Restaurant",
        "location": "Nungambakkam, Chennai",
        "rating": "4.1",
        "phone": "9876500010",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800",
        "menu": [
            ("Chettinad Chicken Curry", 280, False),
            ("Chicken Biryani", 250, False),
            ("Veg Fried Rice", 180, True),
        ],
    },
    {
        "name": "The Brooklyn Creamery Cafe",
        "location": "T. Nagar, Chennai",
        "rating": "4.2",
        "phone": "9876500011",
        "hours": "10:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=800",
        "menu": [
            ("Chocolate Brownie", 140, True),
            ("Chocolate Ice Cream", 120, True),
            ("Vanilla Milkshake", 150, True),
        ],
    },
    {
        "name": "Cream Stone",
        "location": "Adyar, Chennai",
        "rating": "4.4",
        "phone": "9876500012",
        "hours": "12:00 PM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=800",
        "menu": [
            ("Death By Chocolate", 220, True),
            ("Oreo Ice Cream", 180, True),
            ("Brownie Sundae", 200, True),
        ],
    },
    {
        "name": "Pizza Hut",
        "location": "OMR, Chennai",
        "rating": "4.1",
        "phone": "9876500013",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo- pizza",
        "menu": [
            ("Margherita Pizza", 199, True),
            ("Farmhouse Pizza", 299, True),
            ("Chicken Pizza", 349, False),
        ],
    },
    {
        "name": "Domino's Pizza",
        "location": "Velachery, Chennai",
        "rating": "4.2",
        "phone": "9876500014",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1571407970349-bc81e7e96d47?w=800",
        "menu": [
            ("Veggie Pizza", 199, True),
            ("Cheese Burst Pizza", 299, True),
            ("Chicken Dominator", 399, False),
        ],
    },
    {
        "name": "Subway",
        "location": "Anna Nagar, Chennai",
        "rating": "4.0",
        "phone": "9876500015",
        "hours": "10:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1553909489-cd47e0ef937f?w=800",
        "menu": [
            ("Veg Sub", 180, True),
            ("Paneer Tikka Sub", 220, True),
            ("Chicken Teriyaki Sub", 260, False),
        ],
    },
    {
        "name": "McDonald's",
        "location": "T. Nagar, Chennai",
        "rating": "4.1",
        "phone": "9876500016",
        "hours": "10:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
        "menu": [
            ("Veg Burger", 99, True),
            ("McChicken Burger", 159, False),
            ("French Fries", 99, True),
        ],
    },
    {
        "name": "KFC",
        "location": "Adyar, Chennai",
        "rating": "4.0",
        "phone": "9876500017",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=800",
        "menu": [
            ("Hot & Crispy Chicken", 249, False),
            ("Chicken Popcorn", 179, False),
            ("Veg Rice Bowl", 149, True),
        ],
    },
    {
        "name": "Ponnusamy Hotel",
        "location": "Egmore, Chennai",
        "rating": "4.1",
        "phone": "9876500018",
        "hours": "11:00 AM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1547592180-85f173990554?w=800",
        "menu": [
            ("Chicken Chettinad", 280, False),
            ("Mutton Curry", 340, False),
            ("Veg Meals", 160, True),
        ],
    },
    {
        "name": "Madras Coffee House",
        "location": "Mylapore, Chennai",
        "rating": "4.3",
        "phone": "9876500019",
        "hours": "7:00 AM - 10:00 PM",
        "image": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=800",
        "menu": [
            ("Filter Coffee", 40, True),
            ("Masala Tea", 35, True),
            ("Veg Sandwich", 100, True),
        ],
    },
    {
        "name": "Palmshore Restaurant",
        "location": "ECR, Chennai",
        "rating": "4.2",
        "phone": "9876500020",
        "hours": "12:00 PM - 11:00 PM",
        "image": "https://images.unsplash.com/photo-1559847844-5315695dadae?w=800",
        "menu": [
            ("Grilled Chicken", 350, False),
            ("Prawn Fried Rice", 280, False),
            ("Paneer Tikka", 220, True),
        ],
    },
]


class Command(BaseCommand):
    help = "Add 20 sample restaurants with images and menus"

    def handle(self, *args, **options):
        restaurant_category, _ = Category.objects.get_or_create(
            name="Restaurants",
            kind="restaurant"
        )

        food_category, _ = Category.objects.get_or_create(
            name="Main Menu",
            kind="food"
        )

        added_restaurants = 0
        added_foods = 0
        downloaded_images = 0

        for data in RESTAURANTS:
            restaurant, created = Restaurant.objects.get_or_create(
                name=data["name"],
                location=data["location"],
                defaults={
                    "category": restaurant_category,
                    "description": (
                        f"{data['name']} - Restaurant in {data['location']}."
                    ),
                    "phone": data["phone"],
                    "hours": data["hours"],
                    "rating": data["rating"],
                    "delivers": True,
                }
            )

            if created:
                added_restaurants += 1
                self.stdout.write(f"Added restaurant: {restaurant.name}")

            # Fill missing image only; do not overwrite existing images.
            if not restaurant.image:
                try:
                    request = urllib.request.Request(
                        data["image"],
                        headers={"User-Agent": "Mozilla/5.0"}
                    )

                    with urllib.request.urlopen(
                        request, timeout=20
                    ) as response:
                        image_data = response.read()

                    restaurant.image.save(
                        f"restaurant_{restaurant.pk}.jpg",
                        ContentFile(image_data),
                        save=True
                    )

                    downloaded_images += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Image saved: {restaurant.name}"
                        )
                    )

                except Exception as error:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Image download failed for {restaurant.name}: {error}"
                        )
                    )

            for food_name, food_price, is_veg in data["menu"]:
                food, food_created = Food.objects.get_or_create(
                    restaurant=restaurant,
                    name=food_name,
                    defaults={
                        "category": food_category,
                        "description": f"{food_name} from {restaurant.name}",
                        "price": food_price,
                        "available": True,
                        "veg": is_veg,
                    }
                )

                if food_created:
                    added_foods += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("SEED PROCESS COMPLETED"))
        self.stdout.write(f"New restaurants: {added_restaurants}")
        self.stdout.write(f"New food items: {added_foods}")
        self.stdout.write(f"Images downloaded: {downloaded_images}")
        self.stdout.write(
            f"Total restaurants in database: {Restaurant.objects.count()}"
        )
        self.stdout.write(
            f"Total food items in database: {Food.objects.count()}"
        )
