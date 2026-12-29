
import urllib.request
from django.core.files.base import ContentFile
from shop.models import Food

IMAGE_MAP = {
    "biryani": "https://images.unsplash.com/photo-1563379091339-03246963d51a?w=800",
    "idli": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=800",
    "dosa": "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=800",
    "south indian": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800",
    "meals": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=800",
    "north indian": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800",
    "chinese": "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=800",
    "rice": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=800",
    "bread": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=800",
    "arabian": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
    "desserts": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=800",
    "pizza": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800",
    "fast food": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
    "beverages": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=800",
    "drinks": "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=800",
    "starters": "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=800",
    "main course": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=800",
}

def choose_image(food):
    name = food.name.lower()
    category = food.category.name.lower() if food.category else ""

    if "biryani" in name:
        return IMAGE_MAP["biryani"]

    if "idli" in name or "vadai" in name:
        return IMAGE_MAP["idli"]

    if "dosa" in name:
        return IMAGE_MAP["dosa"]

    if "coffee" in name or "tea" in name:
        return IMAGE_MAP["beverages"]

    if "fried rice" in name or "noodles" in name:
        return IMAGE_MAP["chinese"]

    if "pizza" in name or "garlic bread" in name:
        return IMAGE_MAP["pizza"]

    if "ice cream" in name or "brownie" in name or "chocolate" in name:
        return IMAGE_MAP["desserts"]

    if "shawarma" in name or "alfaham" in name or "grill" in name:
        return IMAGE_MAP["arabian"]

    if "burger" in name or "fries" in name or "wings" in name:
        return IMAGE_MAP["fast food"]

    if "naan" in name or "parotta" in name:
        return IMAGE_MAP["bread"]

    if "thali" in name or "meals" in name or "paneer" in name:
        return IMAGE_MAP["north indian"]

    return IMAGE_MAP.get(category, IMAGE_MAP["main course"])


foods = Food.objects.all()
success = 0
failed = 0

for food in foods:
    try:
        url = choose_image(food)
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            image_data = response.read()

        if not image_data:
            raise Exception("Empty image response")

        filename = f"food_{food.id}.jpg"
        food.image.save(filename, ContentFile(image_data), save=True)

        print("Image added:", food.name)
        success += 1

    except Exception as error:
        print("Image failed:", food.name, "-", error)
        failed += 1

print("\nTotal foods:", foods.count())
print("Images added:", success)
print("Failed:", failed)
