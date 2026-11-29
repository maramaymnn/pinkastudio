from django.contrib import admin
from .models import Category, Product, ProductColor, ProductColorImage, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2


class ProductColorInline(admin.TabularInline):
    model = ProductColor
    extra = 1
    fields = (
        "name",
        "main_image",
        "stock_xs",
        "stock_s",
        "stock_m",
        "stock_l",
        "stock_xl",
    )


class ProductColorImageInline(admin.TabularInline):
    model = ProductColorImage
    extra = 3


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "in_stock")
    list_filter = ("category", "in_stock")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductColorInline, ProductImageInline]


@admin.register(ProductColor)
class ProductColorAdmin(admin.ModelAdmin):
    list_display = ("product", "name")
    inlines = [ProductColorImageInline]