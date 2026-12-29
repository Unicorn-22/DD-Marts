from django.core.files.storage import default_storage
import urllib.request
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from shop.models import Category, Restaurant, Food, Product


RESTAURANTS = [
    {
        "name": "A2B",
        "location": "Adyar, Chennai",
        "rating": 4.3,
        "image": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=800",
        "foods": [("Mini Tiffin", 120, True), ("Ghee Pongal", 100, True), ("Masala Dosa", 110, True)]
    },
    {
        "name": "Sangeetha Veg Restaurant",
        "location": "Adyar, Chennai",
        "rating": 4.2,
        "image": "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=800",
        "foods": [("Ghee Roast", 130, True), ("Idli", 50, True), ("Meals", 150, True)]
    },
    {
        "name": "Saravana Bhavan",
        "location": "T Nagar, Chennai",
        "rating": 4.4,
        "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
        "foods": [("Pongal", 90, True), ("Rava Dosa", 120, True), ("South Indian Meals", 160, True)]
    },
    {
        "name": "Dindigul Thalappakatti",
        "location": "Velachery, Chennai",
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
        "foods": [("Chicken Biryani", 280, False), ("Mutton Biryani", 350, False), ("Chicken 65", 180, False)]
    },
    {
        "name": "Zaitoon",
        "location": "OMR, Chennai",
        "rating": 4.2,
        "image": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800",
        "foods": [("Chicken Grill", 320, False), ("Shawarma", 150, False), ("Al Faham", 350, False)]
    },
    {
        "name": "Buhari Hotel",
        "location": "Mount Road, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800",
        "foods": [("Chicken 65", 190, False), ("Chicken Biryani", 260, False), ("Egg Fried Rice", 160, False)]
    },
    {
        "name": "Junior Kuppanna",
        "location": "Anna Nagar, Chennai",
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800",
        "foods": [("Kongu Chicken Biryani", 260, False), ("Mutton Chukka", 280, False), ("Parotta", 40, True)]
    },
    {
        "name": "Salem RR Biryani",
        "location": "T Nagar, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
        "foods": [("Chicken Biryani", 230, False), ("Mutton Biryani", 300, False), ("Chicken Fry", 170, False)]
    },
    {
        "name": "SS Hyderabad Biryani",
        "location": "Tambaram, Chennai",
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
        "foods": [("Hyderabad Chicken Biryani", 250, False), ("Paneer Biryani", 190, True), ("Chicken 65", 180, False)]
    },
    {
        "name": "Anjappar",
        "location": "Nungambakkam, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800",
        "foods": [("Chettinad Chicken", 240, False), ("Parotta", 40, True), ("Fish Fry", 220, False)]
    },
    {
        "name": "Brooklyn Creamery",
        "location": "Velachery, Chennai",
        "rating": 4.2,
        "image": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=800",
        "foods": [("Chocolate Ice Cream", 150, True), ("Vanilla Ice Cream", 130, True), ("Brownie", 120, True)]
    },
    {
        "name": "Cream Stone",
        "location": "Adyar, Chennai",
        "rating": 4.3,
        "image": "https://images.unsplash.com/photo-1501446529957-6226bd447c46?w=800",
        "foods": [("Death By Chocolate", 220, True), ("Oreo Ice Cream", 180, True), ("Fruit Overload", 200, True)]
    },
    {
        "name": "Pizza Hut",
        "location": "Anna Nagar, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800",
        "foods": [("Margherita Pizza", 199, True), ("Farmhouse Pizza", 299, True), ("Garlic Bread", 120, True)]
    },
    {
        "name": "Domino's",
        "location": "OMR, Chennai",
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1579751626657-72bc17010498?w=800",
        "foods": [("Cheese Pizza", 199, True), ("Peppy Paneer", 299, True), ("Garlic Bread", 129, True)]
    },
    {
        "name": "Subway",
        "location": "T Nagar, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
        "foods": [("Veg Sub", 150, True), ("Paneer Sub", 190, True), ("Chicken Sub", 220, False)]
    },
    {
        "name": "McDonald's",
        "location": "Velachery, Chennai",
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
        "foods": [("Veg Burger", 99, True), ("McChicken Burger", 149, False), ("French Fries", 99, True)]
    },
    {
        "name": "KFC",
        "location": "Adyar, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1626645738196-c2a7c87a8f58?w=800",
        "foods": [("Chicken Zinger Burger", 179, False), ("Hot Wings", 199, False), ("Popcorn Chicken", 160, False)]
    },
    {
        "name": "Ponnusamy Hotel",
        "location": "Egmore, Chennai",
        "rating": 3.9,
        "image": "https://images.unsplash.com/photo-1544025162-d76694265947?w=800",
        "foods": [("Chicken Curry", 220, False), ("Mutton Biryani", 320, False), ("Fish Fry", 200, False)]
    },
    {
        "name": "Madras Coffee House",
        "location": "Mylapore, Chennai",
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=800",
        "foods": [("Filter Coffee", 40, True), ("Tea", 25, True), ("Veg Sandwich", 90, True)]
    },
    {
        "name": "Palmshore",
        "location": "OMR, Chennai",
        "rating": 4.2,
        "image": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
        "foods": [("Chicken Grill", 320, False), ("Al Faham", 350, False), ("Shawarma", 160, False)]
    },
]


class Command(BaseCommand):
    help = "Load DD-Marts sample products and 20 restaurants with images"

    def handle(self, *args, **kwargs):

        def get_category(name, kind):
            return Category.objects.get_or_create(
                name=name, kind=kind
            )[0]

        # Preserve existing sample products
        product_categories = {
            name: get_category(name, "product")
            for name in [
                "Electronics", "Fashion", "Beauty & Personal Care",
                "Home & Kitchen", "Grocery", "Accessories",
                "Sports & Fitness", "Other Products"
            ]
        }

        products = [
            ("Wireless Earbuds", "Electronics", 2499, 1799,
             "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=800"),
            ("Slim Fit T-Shirt", "Fashion", 180, 100,
             "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800"),
            ("Black T-Shirt", "Fashion", 149, 119,
             "https://images.unsplash.com/photo-1503341504253-dff4815485f1?w=800"),
            ("Cotton Kurta", "Fashion", 999, 749,
             "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=800"),
            ("Aloe Face Wash", "Beauty & Personal Care", 249, None,
             "https://images.unsplash.com/photo-1556228720-195a672e8a03?w=800"),
            ("Steel Tiffin Box", "Home & Kitchen", 699, 549,
             "https://images.unsplash.com/photo-1600334129128-685c5582fd35?w=800"),
            ("Basmati Rice 5 kg", "Grocery", 650, 599,
             "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=800"),
            ("Leather Wallet", "Accessories", 899, None,
             "https://images.unsplash.com/photo-1627123424574-724758594e93?w=800"),
            ("Yoga Mat", "Sports & Fitness", 799, 599,
             "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800"),
        ]
        # Restaurant cuisine categories
        cuisine_map = {
            "A2B": "South Indian",
            "Sangeetha Veg Restaurant": "South Indian",
            "Saravana Bhavan": "South Indian",
            "Dindigul Thalappakatti": "Biryani",
            "Zaitoon": "Arabian",
            "Buhari Hotel": "Multi Cuisine",
            "Junior Kuppanna": "South Indian",
            "Salem RR Biryani": "Biryani",
            "SS Hyderabad Biryani": "Biryani",
            "Anjappar": "Chettinad",
            "Brooklyn Creamery": "Ice Cream",
            "Cream Stone": "Ice Cream",
            "Pizza Hut": "Pizza",
            "Domino's": "Pizza",
            "Subway": "Fast Food",
            "McDonald's": "Fast Food",
            "KFC": "Fast Food",
            "Ponnusamy Hotel": "Chettinad",
            "Madras Coffee House": "Cafe",
            "Palmshore": "Arabian",
        }

        def get_food_category_name(food_name):
            name = food_name.lower()

            if "biryani" in name:
                return "Biryani"
            elif any(x in name for x in ["ice cream", "brownie", "chocolate", "fruit overload"]):
                return "Desserts"
            elif any(x in name for x in ["coffee", "tea", "juice", "milkshake"]):
                return "Beverages"
            elif any(x in name for x in ["pizza", "garlic bread"]):
                return "Pizza"
            elif any(x in name for x in ["fried rice", "noodles"]):
                return "Chinese"
            elif any(x in name for x in ["burger", "fries", "wings", "popcorn chicken"]):
                return "Fast Food"
            elif any(x in name for x in ["shawarma", "al faham", "grill"]):
                return "Arabian"
            elif any(x in name for x in ["65", "fry", "starter"]):
                return "Starters"
            elif any(x in name for x in ["dosa", "idli", "pongal", "tiffin", "meals"]):
                return "South Indian"
            else:
                return "Main Course"

        # Update restaurants and menu categories
        for data in RESTAURANTS:

            cuisine = cuisine_map.get(data["name"], "Multi Cuisine")
            restaurant_category = get_category(cuisine, "restaurant")

            restaurant, created = Restaurant.objects.get_or_create(
                name=data["name"],
                defaults={
                    "category": restaurant_category,
                    "location": data["location"],
                    "phone": "0000000000",
                    "hours": "8 AM - 11 PM",
                    "rating": data["rating"],
                    "description": data["name"] + " restaurant",
                    "delivers": True,
                }
            )

            restaurant.category = restaurant_category
            restaurant.location = data["location"]
            restaurant.rating = data["rating"]
            restaurant.delivers = True
            restaurant.save()

            # Download missing restaurant images
            if not restaurant.image or not default_storage.exists(restaurant.image.name):
                try:
                    request = urllib.request.Request(
                        data["image"],
                        headers={"User-Agent": "Mozilla/5.0"}
                    )

                    with urllib.request.urlopen(request, timeout=25) as response:
                        image_data = response.read()

                    restaurant.image.save(
                        f"restaurant_{restaurant.pk}.jpg",
                        ContentFile(image_data),
                        save=True
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Restaurant image updated: {data['name']}"
                        )
                    )

                except Exception as error:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Image failed: {data['name']} - {error}"
                        )
                    )

            # Update food categories
            for food_name, food_price, is_veg in data["foods"]:

                category_name = get_food_category_name(food_name)
                food_category = get_category(category_name, "food")

                food, food_created = Food.objects.get_or_create(
                    restaurant=restaurant,
                    name=food_name,
                    defaults={
                        "category": food_category,
                        "price": food_price,
                        "veg": is_veg,
                        "available": True,
                        "description": food_name,
                    }
                )

                if not food_created:
                    food.category = food_category
                    food.price = food_price
                    food.veg = is_veg
                    food.available = True
                    food.save()

        # Fix images for existing sample restaurants
        sample_images = {
            "Sample South Kitchen":
                "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=800",
            "Sample Biryani House":
                "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
        }

        for restaurant_name, image_url in sample_images.items():
            restaurant = Restaurant.objects.filter(
                name=restaurant_name
            ).first()

            if restaurant and (
                not restaurant.image
                or not default_storage.exists(restaurant.image.name)
            ):
                try:
                    request = urllib.request.Request(
                        image_url,
                        headers={"User-Agent": "Mozilla/5.0"}
                    )

                    with urllib.request.urlopen(request, timeout=25) as response:
                        image_data = response.read()

                    restaurant.image.save(
                        f"restaurant_{restaurant.pk}.jpg",
                        ContentFile(image_data),
                        save=True
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Sample image updated: {restaurant_name}"
                        )
                    )

                except Exception as error:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Sample image failed: {restaurant_name} - {error}"
                        )
                    )

        self.stdout.write(
            self.style.SUCCESS("DD-Marts categories and images updated!")
        )
        for name, category, price, discount, image_url in products:
            product, created = Product.objects.get_or_create(
                name=name,
                defaults={
                    "category": product_categories[category],
                    "price": price,
                    "discount_price": discount,
                    "stock": 25,
                    "brand": "DD Select",
                    "description": f"{name} from DD Select."
                }
            )

            if not product.image:
                try:
                    request = urllib.request.Request(
                        image_url,
                        headers={"User-Agent": "Mozilla/5.0"}
                    )
                    with urllib.request.urlopen(request, timeout=25) as response:
                        image_data = response.read()

                    product.image.save(
                        f"product_{product.pk}.jpg",
                        ContentFile(image_data),
                        save=True
                    )

                    self.stdout.write(
                        self.style.SUCCESS(f"Product image downloaded: {name}")
                    )

                except Exception as error:
                    self.stdout.write(
                        self.style.WARNING(f"Product image failed: {name} - {error}")
                    )