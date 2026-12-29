
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView
from shop.api import *

r = DefaultRouter()

for name, sc in [
    ("categories", CategoryS),
    ("products", ProductS),
    ("restaurants", RestaurantS),
    ("foods", FoodS)
]:
    r.register(name, catalog(sc), basename=name)

r.register("orders", Orders, basename="orders")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/register/", Register.as_view()),
    path("api/login/", TokenObtainPairView.as_view()),
    path("api/profile/", Profile.as_view()),
    path("api/google-login/", google_login),
    path("api/cart/", cart),
    path("api/cart/<int:pk>/", cart_item),
    path("api/stats/", stats),
    path("api/", include(r.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
