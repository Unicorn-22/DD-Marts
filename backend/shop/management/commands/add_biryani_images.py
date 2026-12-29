
import urllib.request
from django.core.files.base import ContentFile
from shop.models import Food

url = "https://images.unsplash.com/photo-1666190092689-e3968aa0c32c?auto=format&fit=crop&fm=jpg&q=85&w=800"

foods = Food.objects.filter(name__icontains="biryani", image="")

success = 0

for food in foods:
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()

        food.image.save(
            f"biryani_{food.id}.jpg",
            ContentFile(data),
            save=True
        )
        print("Image added:", food.name)
        success += 1

    except Exception as error:
        print("Failed:", food.name, error)

print("Biryani images added:", success)
