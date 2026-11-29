# store/views.py
from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Category, Product, ProductColor

SIZES = ["XS", "S", "M", "L", "XL"]


def _get_cart(session):
    return session.setdefault("cart", {})


def home(request):
    categories = Category.objects.all()
    products = Product.objects.all().order_by("-created_at")
    cart = _get_cart(request.session)
    cart_count = sum(item["quantity"] for item in cart.values())
    return render(
        request,
        "store/home.html",
        {
            "categories": categories,
            "products": products,
            "cart_count": cart_count,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    colors = list(product.colors.all())
    selected_color = colors[0] if colors else None

    color_id = request.GET.get("color")
    if color_id:
        for c in colors:
            if str(c.id) == str(color_id):
                selected_color = c
                break

    color_images_data = {}
    color_sizes_data = {}
    for c in colors:
        imgs = [c.main_image.url] if c.main_image else []
        imgs += [i.image.url for i in c.images.all()]
        color_images_data[str(c.id)] = imgs
        color_sizes_data[str(c.id)] = [
            {"size": s, "stock": c.get_size_stock(s)} for s in SIZES
        ]

    if selected_color and color_images_data.get(str(selected_color.id)):
        color_gallery = color_images_data[str(selected_color.id)]
    elif product.image:
        color_gallery = [product.image.url]
    else:
        color_gallery = []

    size_choices = [(s, s) for s in SIZES]

    cart = _get_cart(request.session)
    cart_count = sum(item["quantity"] for item in cart.values())
    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "colors": colors,
            "selected_color": selected_color,
            "color_gallery": color_gallery,
            "color_images_json": color_images_data,
            "color_sizes_json": color_sizes_data,
            "size_choices": size_choices,
            "cart_count": cart_count,
        },
    )


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        requested_qty = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        requested_qty = 1
    size = request.POST.get("size", "M")
    color_id = request.POST.get("color_id")
    cart = _get_cart(request.session)

    if product.colors.exists():
        color = get_object_or_404(ProductColor, id=color_id, product=product)
        available = color.get_size_stock(size)
        if available < 1:
            return redirect("store:product_detail", slug=product.slug)

        key = f"c_{color.id}_{size}"
        current_qty = cart[key]["quantity"] if key in cart else 0
        new_qty = min(current_qty + requested_qty, available)

        cart[key] = {
            "product_id": product.id,
            "color_id": color.id,
            "size": size,
            "label": f"{product.name} ({color.name} / {size})",
            "price": str(product.price),
            "quantity": new_qty,
        }
    else:
        if not product.in_stock:
            return redirect("store:product_detail", slug=product.slug)

        key = f"p_{product.id}"
        current_qty = cart[key]["quantity"] if key in cart else 0
        cart[key] = {
            "product_id": product.id,
            "color_id": None,
            "size": None,
            "label": product.name,
            "price": str(product.price),
            "quantity": current_qty + requested_qty,
        }

    request.session.modified = True
    return redirect("store:cart_detail")


def cart_detail(request):
    cart = _get_cart(request.session)
    items = []
    total = Decimal("0.00")

    for key, item in cart.items():
        product = Product.objects.filter(id=item["product_id"]).first()
        if not product:
            continue

        unit_price = product.price
        subtotal = unit_price * item["quantity"]
        total += subtotal
        items.append(
            {
                "key": key,
                "product": product,
                "label": item.get("label", product.name),
                "quantity": item["quantity"],
                "unit_price": unit_price,
                "subtotal": subtotal,
            }
        )

    cart_count = sum(entry["quantity"] for entry in items)
    return render(
        request,
        "store/cart_detail.html",
        {"items": items, "total": total, "cart_count": cart_count},
    )


@require_POST
def remove_from_cart(request, item_key):
    cart = _get_cart(request.session)
    if item_key in cart:
        del cart[item_key]
        request.session.modified = True
    return redirect("store:cart_detail")