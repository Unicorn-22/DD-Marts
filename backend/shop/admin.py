from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
admin.site.site_header = "DD-Mart's admin"

@admin.register(User)
class U(UserAdmin):
    list_display = ("email","full_name","phone","is_active","is_staff"); ordering = ("email",); search_fields = ("email","full_name")
    fieldsets = ((None,{"fields":("email","password","full_name","phone","address")}),("Access",{"fields":("is_active","is_staff","is_superuser","groups","user_permissions")}))
    add_fieldsets = ((None,{"fields":("email","full_name","password1","password2")}),)

class Lines(admin.TabularInline):
    model = OrderItem; extra = 0; can_delete = False; readonly_fields = ("product","name","price","quantity")
    def has_add_permission(self, *a): return False

@admin.register(Order)
class O(admin.ModelAdmin):
    list_display = ("id","name","phone","kind","total","status","created"); list_filter = ("status","kind"); inlines = [Lines]
    readonly_fields = ("user","kind","delivery","total")
    def has_add_permission(self, r): return False
    def has_delete_permission(self, r, o=None): return False

for model in (Category, Product, Restaurant, Food):
    admin.site.register(model, type("A",(admin.ModelAdmin,),{"search_fields":["name"]}))
