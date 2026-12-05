from django.test import TestCase
from .models import Category, Dish


class MenuModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Піца")
        self.dish = Dish.objects.create(
            category=self.category,
            name="Маргарита",
            description="Класична піца з томатами та моцарелою",
            price="180.00",
        )

    def test_category_string_representation(self):
        category = Category.objects.get(id=self.category.id)
        self.assertEqual(str(category), "Піца")

    def test_dish_string_representation(self):
        dish = Dish.objects.get(id=self.dish.id)
        self.assertEqual(str(dish), "Маргарита")

    def test_dish_price(self):
        dish = Dish.objects.get(id=self.dish.id)
        self.assertEqual(str(dish.price), "180.00")