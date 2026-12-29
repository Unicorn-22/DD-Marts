
import json
import mimetypes
import re
import time
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from django.conf import settings
from django.db import transaction
from shop.models import Category, Product


DUMMY_API = "https://dummyjson.com/products?limit=0"
MAKEUP_API = "https://makeup-api.herokuapp.com/api/v1/products.json"

CATEGORY_MAP = {
    "Fashion": [
        "mens-shirts", "mens-shoes", "mens-watches", "tops",
        "womens-dresses", "womens-shoes", "womens-watches",
        "womens-bags", "sunglasses",
    ],
    "Electronics": [
        "laptops", "smartphones", "tablets", "mobile-accessories",
    ],
    "Home & Kitchen": [
        "furniture", "home-decoration", "kitchen-accessories",
    ],
    "Beauty": [
        "beauty", "fragrances", "skin-care", "womens-jewellery",
    ],
    "Grocery": ["groceries"],
}


def get_json(url):
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        },
    )
    with urlopen(request, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))


def download_image(url):
    if not url:
        raise RuntimeError("Image URL is empty.")

    if url.startswith("//"):
        url = "https:" + url
    elif url.startswith("http://"):
        url = "https://" + url[7:]

    last_error = None

    for attempt in range(3):
        try:
            request = Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Accept": "image/avif,image/webp,image/*,*/*",
                },
            )

            with urlopen(request, timeout=45) as response:
                image_bytes = response.read()
                content_type = response.headers.get(
                    "Content-Type", ""
                ).split(";")[0].lower()

            if not content_type.startswith("image/"):
                raise RuntimeError(
                    f"URL did not return an image: {url}"
                )

            if len(image_bytes) < 500:
                raise RuntimeError("Downloaded image is too small.")

            extension = Path(urlparse(url).path).suffix.lower()

            if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
                extension = mimetypes.guess_extension(
                    content_type
                ) or ".jpg"

            if extension == ".jpe":
                extension = ".jpg"

            return image_bytes, extension

        except Exception as error:
            last_error = error
            time.sleep(1)

    raise RuntimeError(
        f"Image download failed: {url}\n{last_error}"
    )


def make_product(
    source_id, title, description, brand, price,
    stock, rating, image_urls, discount=0
):
    return {
        "source_id": str(source_id),
        "title": str(title or "Product")[:255],
        "description": str(description or ""),
        "brand": str(brand or "DD Mart")[:100],
        "price": price,
        "stock": stock,
        "rating": rating,
        "discount": discount,
        "image_urls": image_urls,
    }


print("\nSTEP 1: Fetching product catalogues...")

dummy_data = get_json(DUMMY_API)
dummy_products = dummy_data.get("products", [])

if not dummy_products:
    raise RuntimeError("DummyJSON returned no products.")

makeup_products = get_json(MAKEUP_API)

if not isinstance(makeup_products, list):
    raise RuntimeError("Makeup API returned invalid data.")


print("DummyJSON products:", len(dummy_products))
print("Makeup API products:", len(makeup_products))


print("\nSTEP 2: Selecting 20 products per category...")

selected = {}

for category_name, source_categories in CATEGORY_MAP.items():
    matches = [
        item for item in dummy_products
        if item.get("category") in source_categories
    ]

    unique = {}
    for item in matches:
        unique[item["id"]] = item

    matches = list(unique.values())

    if category_name == "Beauty":
        beauty_items = []

        for item in matches[:16]:
            urls = list(item.get("images") or [])
            if item.get("thumbnail"):
                urls.append(item["thumbnail"])

            beauty_items.append(
                make_product(
                    source_id=f"dummy_{item['id']}",
                    title=item.get("title"),
                    description=item.get("description"),
                    brand=item.get("brand"),
                    price=item.get("price", 1),
                    stock=item.get("stock", 10),
                    rating=item.get("rating", 0),
                    image_urls=urls,
                    discount=item.get("discountPercentage", 0),
                )
            )

        extra_count = 0

        for item in makeup_products:
            image_url = (
                item.get("image_link")
                or item.get("api_featured_image")
            )

            if not image_url or not item.get("name"):
                continue

            beauty_items.append(
                make_product(
                    source_id=f"makeup_{item.get('id')}",
                    title=item.get("name"),
                    description=item.get("description"),
                    brand=item.get("brand"),
                    price=item.get("price") or 1.01,
                    stock=10,
                    rating=0,
                    image_urls=[
                        image_url,
                        item.get("api_featured_image"),
                    ],
                )
            )

            extra_count += 1

            if extra_count == 4:
                break

        if len(beauty_items) < 20:
            raise RuntimeError(
                "Beauty category does not have 20 products."
            )

        selected[category_name] = beauty_items[:20]

    else:
        if len(matches) < 20:
            raise RuntimeError(
                f"{category_name}: only {len(matches)} products found."
            )

        selected[category_name] = []

        for item in matches[:20]:
            urls = list(item.get("images") or [])
            if item.get("thumbnail"):
                urls.append(item["thumbnail"])

            selected[category_name].append(
                make_product(
                    source_id=f"dummy_{item['id']}",
                    title=item.get("title"),
                    description=item.get("description"),
                    brand=item.get("brand"),
                    price=item.get("price", 1),
                    stock=item.get("stock", 10),
                    rating=item.get("rating", 0),
                    image_urls=urls,
                    discount=item.get("discountPercentage", 0),
                )
            )

    print(category_name, ":", len(selected[category_name]))


print("\nSTEP 3: Downloading all 100 images...")
print("Please wait. Do not close this terminal.")

downloaded_images = {}

for category_name, items in selected.items():
    for index, item in enumerate(items, start=1):
        last_error = None

        for image_url in item["image_urls"]:
            if not image_url:
                continue

            try:
                downloaded_images[item["source_id"]] = (
                    download_image(image_url)
                )
                break
            except Exception as error:
                last_error = error

        if item["source_id"] not in downloaded_images:
            raise RuntimeError(
                f"Image failed: {item['title']}\n{last_error}"
            )

        print(
            f"{category_name}: {index}/20 images downloaded"
        )

if len(downloaded_images) != 100:
    raise RuntimeError(
        f"Expected 100 images, got {len(downloaded_images)}."
    )


print("\nSTEP 4: Saving image files...")

media_folder = Path(settings.MEDIA_ROOT) / "images"
media_folder.mkdir(parents=True, exist_ok=True)

image_names = {}

for category_name, items in selected.items():
    slug = re.sub(
        r"[^a-z0-9]+", "_", category_name.lower()
    ).strip("_")

    for item in items:
        image_bytes, extension = downloaded_images[
            item["source_id"]
        ]

        safe_id = re.sub(
            r"[^a-zA-Z0-9_]+", "_", item["source_id"]
        )

        filename = f"ddm_{slug}_{safe_id}{extension}"
        file_path = media_folder / filename

        file_path.write_bytes(image_bytes)

        image_names[item["source_id"]] = (
            f"images/{filename}"
        )

print("100 image files saved.")


print("\nSTEP 5: Updating database...")

with transaction.atomic():

    for category_name, items in selected.items():

        category, _ = Category.objects.get_or_create(
            name=category_name,
            kind="product",
        )

        existing = list(
            Product.objects.filter(
                category=category
            ).order_by("id")
        )

        if len(existing) > 20:
            print(
                "WARNING:", category_name,
                "already has more than 20 products."
            )

        for index, item in enumerate(items):

            if index < len(existing):
                product = existing[index]
            else:
                product = Product(category=category)

            price = Decimal(
                str(item["price"])
            ).quantize(Decimal("0.01"))

            if price < Decimal("1.00"):
                price = Decimal("1.01")

            discount = Decimal(
                str(item["discount"] or 0)
            )

            discount_price = None

            if discount > 0:
                calculated = (
                    price * (Decimal("100") - discount)
                    / Decimal("100")
                ).quantize(Decimal("0.01"))

                if calculated >= Decimal("1.00"):
                    discount_price = calculated

            rating = Decimal(
                str(item["rating"] or 0)
            ).quantize(Decimal("0.01"))

            product.name = item["title"]
            product.description = item["description"]
            product.brand = item["brand"]
            product.price = price
            product.discount_price = discount_price
            product.stock = max(0, int(item["stock"] or 0))
            product.rating = rating
            product.sold = 0
            product.category = category
            product.image.name = image_names[
                item["source_id"]
            ]

            product.save()

        print(
            category_name,
            "database update completed."
        )


print("\nIMPORT COMPLETED!")

total = 0

for category_name in CATEGORY_MAP:
    count = Product.objects.filter(
        category__name=category_name,
        category__kind="product",
    ).count()

    total += count
    print(f"{category_name}: {count} products")

print("TOTAL IN FIVE CATEGORIES:", total)
print("TOTAL PRODUCTS IN DATABASE:", Product.objects.count())
print("IMAGE FOLDER:", media_folder)
