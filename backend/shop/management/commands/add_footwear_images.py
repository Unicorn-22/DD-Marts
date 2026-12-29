import urllib.request
from django.core.files.base import ContentFile
from shop.models import Product

shoe_images = {
    "Men's Casual Sneakers": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600",
    "Men's Formal Shoes": "https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=600",
    "Women's Fashion Heels": "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=600",
    "Women's Casual Flats": "https://images.unsplash.com/photo-1562273138-f46be4ebdf33?w=600",
    "Running Sports Shoes": "https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=600",
    "Training Sports Shoes": "https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=600",
    "Everyday Casual Shoes": "https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?w=600",
    "Canvas Sneakers": "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=600",
    "Comfort Sandals": "https://images.unsplash.com/photo-1603487742131-4160ec999306?w=600",
    "Daily Wear Slippers": "https://images.unsplash.com/photo-1582897085656-c636d006a246?w=600",
}

for name, url in shoe_images.items():
    product = Product.objects.filter(name=name).first()

    if not product:
        print("Product not found:", name)
        continue

    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()

        product.image.save(
            name.lower().replace(" ", "_").replace("'", "") + ".jpg",
            ContentFile(data),
            save=True
        )
        print("Image added:", name)

    except Exception as e:
        print("Image failed:", name, e)

print("Footwear image process completed!")