from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator as Min
from django.db import models as m, transaction

class Users(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        u = self.model(email=self.normalize_email(email).lower(), **extra); u.set_password(password); u.save(); return u
    def create_superuser(self, email, password, **extra):
        return self.create_user(email, password, is_staff=True, is_superuser=True, **extra)

class User(AbstractUser):
    username = first_name = last_name = None
    email = m.EmailField(unique=True)
    full_name = m.CharField(max_length=100)
    phone = m.CharField(max_length=15, blank=True)
    address = m.TextField(blank=True)
    USERNAME_FIELD, REQUIRED_FIELDS = "email", ["full_name"]
    objects = Users()

class Category(m.Model):
    name = m.CharField(max_length=60)
    kind = m.CharField(max_length=10, choices=[(k,k.title()) for k in ("product","restaurant","food")])
    class Meta:
        unique_together = ("name","kind"); verbose_name_plural = "categories"
    def __str__(self): return f"{self.name} ({self.kind})"

def price(): return m.DecimalField(max_digits=10, decimal_places=2, validators=[Min(1)])

class Item(m.Model):
    name = m.CharField(max_length=120, db_index=True)
    image = m.ImageField(upload_to="images/", blank=True)
    description = m.TextField(blank=True)
    created = m.DateTimeField(auto_now_add=True)
    class Meta: abstract = True
    def __str__(self): return self.name

class Product(Item):
    category = m.ForeignKey(Category, m.PROTECT, limit_choices_to={"kind":"product"})
    brand = m.CharField(max_length=60, blank=True)
    price = price()
    discount_price = m.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[Min(1)])
    stock = m.PositiveIntegerField(default=0)
    rating = m.DecimalField(max_digits=2, decimal_places=1, default=4)
    sold = m.PositiveIntegerField(default=0)
    @property
    def final_price(self): return self.discount_price or self.price
    def clean(self):
        if self.discount_price and self.price and self.discount_price > self.price:
            raise ValidationError("Discount price cannot exceed price.")

class Restaurant(Item):
    category = m.ForeignKey(
        Category,
        m.PROTECT,
        limit_choices_to={"kind": "restaurant"}
    )

    additional_categories = m.ManyToManyField(
        Category,
        blank=True,
        related_name="additional_restaurants",
        limit_choices_to={"kind": "restaurant"}
    )

    location = m.CharField(max_length=150)
    phone = m.CharField(max_length=15)
    hours = m.CharField(max_length=60)
    rating = m.DecimalField(max_digits=2, decimal_places=1, default=4)
    delivers = m.BooleanField(default=True)
class Food(Item):
    restaurant = m.ForeignKey(Restaurant, m.CASCADE, related_name="menu")
    category = m.ForeignKey(Category, m.PROTECT, limit_choices_to={"kind":"food"})
    price = price()
    available = m.BooleanField(default=True)
    veg = m.BooleanField(default=True)

class CartItem(m.Model):
    user = m.ForeignKey(User, m.CASCADE)
    product = m.ForeignKey(Product, m.CASCADE, null=True, blank=True)
    food = m.ForeignKey(Food, m.CASCADE, null=True, blank=True)
    quantity = m.PositiveIntegerField(default=1)
    size = m.CharField(max_length=4, blank=True)
    color = m.CharField(max_length=12, blank=True)
    class Meta:
        constraints = [m.UniqueConstraint(fields=["user","product","size","color"], name="one_product"),
                       m.UniqueConstraint(fields=["user","food"], name="one_food")]

STATUSES = ["Pending","Confirmed","Preparing","Out for Delivery","Delivered","Cancelled"]
class Order(m.Model):
    user = m.ForeignKey(User, m.PROTECT)
    kind = m.CharField(max_length=10)
    name = m.CharField(max_length=100)
    phone = m.CharField(max_length=15)
    address = m.TextField()
    notes = m.TextField(blank=True)
    delivery = m.DecimalField(max_digits=8, decimal_places=2)
    total = m.DecimalField(max_digits=12, decimal_places=2)
    status = m.CharField(max_length=20, choices=[(s,s) for s in STATUSES], default="Pending", db_index=True)
    created = m.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]
    def clean(self):
        old = Order.objects.filter(pk=self.pk).first()
        if old and old.status == "Cancelled" and self.status != "Cancelled":
            raise ValidationError("A cancelled order cannot be reopened.")
    @transaction.atomic
    def save(self, *a, **k):
        old = Order.objects.select_for_update().filter(pk=self.pk).first()
        super().save(*a, **k)
        if old and old.status != "Cancelled" and self.status == "Cancelled":
            for i in self.items.filter(product__isnull=False):
                Product.objects.filter(pk=i.product_id).update(stock=m.F("stock")+i.quantity, sold=m.F("sold")-i.quantity)

class OrderItem(m.Model):
    order = m.ForeignKey(Order, m.CASCADE, related_name="items")
    product = m.ForeignKey(Product, m.SET_NULL, null=True, blank=True)
    name = m.CharField(max_length=120)
    price = m.DecimalField(max_digits=10, decimal_places=2)
    quantity = m.PositiveIntegerField()
