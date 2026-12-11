from cart.cart import Cart
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from menu.models import Dish


class CartDetailView(View):
    def get(self, request, *args, **kwargs):
        cart = Cart(request)
        return render(request, "cart/cart_detail.html", {"cart": cart})


class CartAddView(View):
    def post(self, request, dish_id):
        cart = Cart(request)
        dish = get_object_or_404(Dish, id=dish_id, available=True)

        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1

        quantity = min(max(quantity, 1), 20)
        update = request.POST.get("update") == "True"

        cart.add(dish=dish, quantity=quantity, update_quantity=update)
        if update:
            messages.success(request, f"Кількість для «{dish.name}» оновлено.")
        else:
            messages.success(request, f"Страву «{dish.name}» додано до кошика.")
        return redirect("cart_detail")


class CartRemoveView(View):
    def post(self, request, dish_id):
        cart = Cart(request)
        dish = get_object_or_404(Dish, id=dish_id)
        cart.remove(dish)
        messages.info(request, f"Страву «{dish.name}» видалено з кошика.")
        return redirect("cart_detail")