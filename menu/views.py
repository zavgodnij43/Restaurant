from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CategoryForm, DishForm
from .models import Category, Dish


def dish_list(request):
    categories = Category.objects.all()
    category_id = request.GET.get("category")
    if category_id:
        dishes = Dish.objects.filter(category_id=category_id)
    else:
        dishes = Dish.objects.all()
    return render(request, "menu/dish_list.html", {
        "categories": categories,
        "dishes": dishes,
        "selected_category": category_id,
    })


def dish_detail(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    return render(request, "menu/dish_detail.html", {"dish": dish})


@staff_member_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dish_list")
    else:
        form = CategoryForm()
    return render(request, "menu/item_form.html", {
        "form": form,
        "title": "Додати категорію",
    })


@staff_member_required
def dish_create(request):
    if request.method == "POST":
        form = DishForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("dish_list")
    else:
        form = DishForm()
    return render(request, "menu/item_form.html", {
        "form": form,
        "title": "Додати страву",
    })


@staff_member_required
def dish_edit(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    if request.method == "POST":
        form = DishForm(request.POST, request.FILES, instance=dish)
        if form.is_valid():
            form.save()
            return redirect("dish_detail", pk=dish.pk)
    else:
        form = DishForm(instance=dish)
    return render(request, "menu/item_form.html", {
        "form": form,
        "title": f"Редагувати: {dish.name}",
    })


@staff_member_required
def dish_delete(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    if request.method == "POST":
        dish.delete()
        return redirect("dish_list")
    return render(request, "menu/dish_confirm_delete.html", {"dish": dish})