# store/models.py
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="products"
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    subtitle = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="products/")
    is_featured = models.BooleanField(default=False)
    in_stock = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def refresh_stock_status(self):
        colors = self.colors.all()
        if colors.exists():
            total_stock = sum(c.total_stock() for c in colors)
            self.in_stock = total_stock > 0
            self.save(update_fields=["in_stock"])

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="gallery_images"
    )
    image = models.ImageField(upload_to="products/gallery/")

    def __str__(self):
        return f"{self.product.name} image"


class ProductColor(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="colors"
    )
    name = models.CharField(max_length=50)
    main_image = models.ImageField(upload_to="products/colors/")
    stock_xs = models.PositiveIntegerField(default=0)
    stock_s = models.PositiveIntegerField(default=0)
    stock_m = models.PositiveIntegerField(default=0)
    stock_l = models.PositiveIntegerField(default=0)
    stock_xl = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("product", "name")

    def total_stock(self):
        return (
            self.stock_xs
            + self.stock_s
            + self.stock_m
            + self.stock_l
            + self.stock_xl
        )

    def get_size_stock(self, size):
        mapping = {
            "XS": self.stock_xs,
            "S": self.stock_s,
            "M": self.stock_m,
            "L": self.stock_l,
            "XL": self.stock_xl,
        }
        return mapping.get(size, 0)

    def deduct_stock(self, size, qty):
        field_map = {
            "XS": "stock_xs",
            "S": "stock_s",
            "M": "stock_m",
            "L": "stock_l",
            "XL": "stock_xl",
        }
        field_name = field_map.get(size)
        if not field_name:
            return False
        current = getattr(self, field_name)
        if current < qty:
            return False
        setattr(self, field_name, current - qty)
        self.save()
        return True

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.product.refresh_stock_status()

    def __str__(self):
        return f"{self.product.name} - {self.name}"


class ProductColorImage(models.Model):
    color = models.ForeignKey(
        ProductColor, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="products/colors/gallery/")

    def __str__(self):
        return f"{self.color} image"