
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.db.models import F, Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from rest_framework import serializers as s
from rest_framework import viewsets, generics, mixins
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from rest_framework_simplejwt.tokens import RefreshToken

from .models import *


# ==========================================
# USER SERIALIZER
# ==========================================

class UserS(s.ModelSerializer):
    password = s.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "id", "full_name", "email", "phone",
            "address", "password", "is_staff"
        ]
        read_only_fields = ["is_staff"]

    def validate_email(self, v):
        v = v.lower()

        if User.objects.exclude(
            pk=getattr(self.instance, "pk", None)
        ).filter(email=v).exists():
            raise s.ValidationError("Email already registered.")

        return v

    def validate_password(self, v):
        validate_password(v)
        return v

    def create(self, d):
        if not d.get("password"):
            raise s.ValidationError({"password": "Required."})

        return User.objects.create_user(**d)

    def update(self, u, d):
        d.pop("password", None)
        return super().update(u, d)


# ==========================================
# REGISTRATION AND PROFILE
# ==========================================

class Register(generics.CreateAPIView):
    serializer_class = UserS
    permission_classes = [AllowAny]
    authentication_classes = []


class Profile(generics.RetrieveUpdateAPIView):
    serializer_class = UserS
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ==========================================
# GOOGLE LOGIN
# ==========================================

@api_view(["POST"])
@permission_classes([AllowAny])
def google_login(request):

    credential = request.data.get("credential")

    if not credential:
        return Response(
            {"detail": "Google credential is required."},
            status=400
        )

    if not settings.GOOGLE_CLIENT_ID:
        return Response(
            {"detail": "Google Client ID is not configured."},
            status=500
        )

    try:
        idinfo = id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )

        if not idinfo.get("email_verified"):
            return Response(
                {"detail": "Google email is not verified."},
                status=400
            )

        email = idinfo["email"].lower()
        name = idinfo.get("name") or email.split("@")[0]

        user, created = User.objects.get_or_create(
            email=email,
            defaults={"full_name": name}
        )

        if created:
            user.set_unusable_password()
            user.save()

        refresh = RefreshToken.for_user(user)

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserS(user).data,
            "created": created
        })

    except ValueError:
        return Response(
            {"detail": "Invalid Google token."},
            status=401
        )


# ==========================================
# DYNAMIC SERIALIZERS
# ==========================================

def ser(model_, **extra):

    meta = type(
        "Meta",
        (),
        {
            "model": model_,
            "fields": "__all__"
        }
    )

    return type(
        model_.__name__ + "S",
        (s.ModelSerializer,),
        {
            "Meta": meta,
            **extra
        }
    )


CategoryS = ser(Category)

ProductS = ser(
    Product,
    final_price=s.ReadOnlyField(),
    category_name=s.ReadOnlyField(source="category.name")
)

RestaurantS = ser(
    Restaurant,
    category_name=s.ReadOnlyField(source="category.name")
)

FoodS = ser(
    Food,
    category_name=s.ReadOnlyField(source="category.name")
)


# ==========================================
# PRODUCT / RESTAURANT / FOOD CATALOG
# ==========================================

class Catalog(viewsets.ReadOnlyModelViewSet):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_queryset(self):

        model = self.serializer_class.Meta.model

        q = model.objects.all().order_by("-id")
        p = self.request.query_params

        # SEARCH
        if p.get("search"):
            q = q.filter(
                Q(name__icontains=p["search"]) |
                Q(description__icontains=p["search"])
            )

        # CATEGORY FILTER
        if p.get("category", "").isdigit():

            category_id = int(p["category"])

            if model is Restaurant:

                q = q.filter(
                    Q(category_id=category_id) |
                    Q(additional_categories__id=category_id)
                ).distinct()

            else:
                q = q.filter(category_id=category_id)

        # RESTAURANT FOOD FILTER
        if p.get("restaurant", "").isdigit() and model is Food:
            q = q.filter(
                restaurant_id=p["restaurant"]
            )

        # PRODUCT SORTING
        if model is Product:

            q = q.annotate(
                cost=Coalesce("discount_price", "price")
            )

            order = {
                "low": "cost",
                "high": "-cost",
                "best": "-sold"
            }.get(p.get("sort"))

            if order:
                q = q.order_by(order)

        return q


def catalog(sc):

    return type(
        sc.__name__ + "V",
        (Catalog,),
        {
            "serializer_class": sc
        }
    )


# ==========================================
# CART DATA
# ==========================================

def cart_data(user):

    groups = {
        "product": [],
        "food": []
    }

    items = CartItem.objects.filter(
        user=user
    ).select_related(
        "product",
        "food__restaurant"
    )

    for c in items:

        o = c.product or c.food

        price = (
            o.final_price
            if c.product
            else o.price
        )

        ok = (
            o.stock >= c.quantity
            if c.product
            else o.available and o.restaurant.delivers
        )

        groups[
            "product" if c.product else "food"
        ].append({

            "id": c.id,

            "name": o.name + (
                f" ({c.size}, {c.color})"
                if c.size else ""
            ),

            "price": price,
            "quantity": c.quantity,
            "ok": ok,

            "restaurant": (
                None if c.product else o.restaurant_id
            )
        })

    out = {}

    for k, items in groups.items():

        sub = sum(
            i["price"] * i["quantity"]
            for i in items
        )

        fee = (
            0 if not items or (
                k == "product" and sub >= 499
            ) else 40
        )

        out[k] = {
            "items": items,
            "subtotal": sub,
            "delivery": fee,
            "total": sub + fee
        }

    return out


# ==========================================
# VALIDATION HELPERS
# ==========================================

def quantity(v):

    try:
        n = int(v)

    except (TypeError, ValueError):
        raise s.ValidationError(
            {"detail": "Invalid quantity."}
        )

    if not 1 <= n <= 20:
        raise s.ValidationError(
            {"detail": "Quantity must be 1 to 20."}
        )

    return n


def quantity_id(v):

    if not str(v).isdigit():
        raise s.ValidationError(
            {"detail": "Invalid item."}
        )

    return int(v)


# ==========================================
# CART API
# ==========================================

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def cart(request):

    if request.method == "POST":

        kind = (
            "food"
            if request.data.get("kind") == "food"
            else "product"
        )

        obj = get_object_or_404(
            Food if kind == "food" else Product,
            pk=quantity_id(request.data.get("id"))
        )

        opts = {
            "size": "",
            "color": ""
        }

        if kind == "product" and obj.category.name == "Fashion":

            opts = {
                "size": request.data.get("size") or "M",
                "color": request.data.get("color") or "Navy"
            }

            if opts["size"] not in (
                "S", "M", "L", "XL", "XXL"
            ) or opts["color"] not in (
                "Navy", "Blue", "Sky", "Tan"
            ):

                raise s.ValidationError(
                    {"detail": "Invalid size or colour."}
                )

        c = CartItem.objects.filter(
            user=request.user,
            **{kind: obj},
            **opts
        ).first()

        n = quantity(
            (c.quantity if c else 0) + 1
        )

        if kind == "product" and obj.stock < n:
            raise s.ValidationError(
                {"detail": "Not enough stock."}
            )

        if kind == "food":

            if not (
                obj.available and obj.restaurant.delivers
            ):
                raise s.ValidationError(
                    {"detail": "This item is unavailable."}
                )

            if CartItem.objects.filter(
                user=request.user,
                food__isnull=False
            ).exclude(
                food__restaurant=obj.restaurant
            ).exists():

                raise s.ValidationError({
                    "detail": (
                        "Your cart has food from another restaurant. "
                        "Order or remove it first."
                    )
                })

        CartItem.objects.update_or_create(
            user=request.user,
            **{kind: obj},
            **opts,
            defaults={
                "quantity": n
            }
        )

    return Response(
        cart_data(request.user)
    )


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def cart_item(request, pk):

    c = get_object_or_404(
        CartItem,
        pk=pk,
        user=request.user
    )

    if request.method == "DELETE":

        c.delete()

    else:

        c.quantity = quantity(
            request.data.get("quantity")
        )

        if c.product and c.product.stock < c.quantity:
            raise s.ValidationError(
                {"detail": "Not enough stock."}
            )

        c.save()

    return Response(
        cart_data(request.user)
    )


# ==========================================
# ORDER SERIALIZERS
# ==========================================

ItemS = type(
    "ItemS",
    (s.ModelSerializer,),
    {
        "Meta": type(
            "Meta",
            (),
            {
                "model": OrderItem,
                "fields": [
                    "name",
                    "price",
                    "quantity"
                ]
            }
        )
    }
)


class OrderS(s.ModelSerializer):

    items = ItemS(
        many=True,
        read_only=True
    )

    phone = s.RegexField(
        r"^\+?\d{10,14}$"
    )

    class Meta:
        model = Order
        fields = "__all__"

        read_only_fields = [
            "user",
            "delivery",
            "total",
            "status",
            "kind"
        ]


# ==========================================
# ORDER API
# ==========================================

class Orders(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):

    serializer_class = OrderS
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related("items")

    @transaction.atomic
    def create(self, request):

        User.objects.select_for_update().get(
            pk=request.user.pk
        )

        kind = request.data.get("kind")

        if kind not in ("product", "food"):
            raise s.ValidationError(
                {"detail": "Invalid order type."}
            )

        data = OrderS(data=request.data)
        data.is_valid(raise_exception=True)

        group = cart_data(request.user)[kind]

        if not group["items"]:
            raise s.ValidationError(
                {"detail": "Cart is empty."}
            )

        order = data.save(
            user=request.user,
            kind=kind,
            delivery=group["delivery"],
            total=group["total"]
        )

        for c in CartItem.objects.filter(
            user=request.user,
            **{kind + "__isnull": False}
        ):

            if kind == "product":

                updated = Product.objects.filter(
                    pk=c.product_id,
                    stock__gte=c.quantity
                ).update(
                    stock=F("stock") - c.quantity,
                    sold=F("sold") + c.quantity
                )

                if not updated:
                    raise s.ValidationError({
                        "detail": (
                            f"{c.product.name} is out of stock."
                        )
                    })

                name = c.product.name + (
                    f" ({c.size}, {c.color})"
                    if c.size else ""
                )

                cost = c.product.final_price

            else:

                if not c.food.available:
                    raise s.ValidationError({
                        "detail": (
                            f"{c.food.name} is unavailable."
                        )
                    })

                name = c.food.name
                cost = c.food.price

            OrderItem.objects.create(
                order=order,
                product=c.product,
                name=name,
                price=cost,
                quantity=c.quantity
            )

            c.delete()

        return Response(
            OrderS(order).data,
            status=201
        )

    @action(
        detail=True,
        methods=["post"]
    )
    @transaction.atomic
    def cancel(self, request, pk=None):

        o = self.get_object()

        o = Order.objects.select_for_update().get(
            pk=o.pk
        )

        if o.status not in (
            "Pending",
            "Confirmed"
        ):

            raise s.ValidationError({
                "detail": (
                    "This order can no longer be cancelled."
                )
            })

        o.status = "Cancelled"
        o.save()

        return Response(
            OrderS(o).data
        )


# ==========================================
# ADMIN DASHBOARD STATISTICS
# ==========================================

@api_view(["GET"])
@permission_classes([IsAdminUser])
def stats(request):

    return Response({

        "Users": User.objects.count(),

        "Products": Product.objects.count(),

        "Restaurants": Restaurant.objects.count(),

        "Food items": Food.objects.count(),

        "Orders": Order.objects.count(),

        "Revenue (delivered)": (
            Order.objects.filter(
                status="Delivered"
            ).aggregate(
                x=Sum("total")
            )["x"] or 0
        ),

        "recent": OrderS(
            Order.objects.all()[:5],
            many=True
        ).data

    })
