from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from menu.models import Category, Dish
from .models import Review


class ReviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="reviewer", password="password123")
        self.other_user = User.objects.create_user(username="other", password="password123")
        self.staff = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="password123"
        )

        self.category = Category.objects.create(name="Супи")
        self.dish = Dish.objects.create(
            name="Грибний суп",
            category=self.category,
            description="Ароматний суп з білими грибами",
            price="140.00",
            available=True,
        )
        self.unavailable_dish = Dish.objects.create(
            name="Крем-суп з гарбуза",
            category=self.category,
            description="Тимчасово недоступний",
            price="130.00",
            available=False,
        )

    def test_create_review_defaults_to_unapproved(self):
        review = Review.objects.create(
            dish=self.dish,
            user=self.user,
            rating=5,
            text="Дуже смачно!",
        )
        self.assertFalse(review.is_approved)
        self.assertEqual(str(review), f"Відгук від {self.user.username} на {self.dish.name}")

    def test_rating_bounds_validation(self):
        low_review = Review(dish=self.dish, user=self.user, rating=0, text="Замало")
        with self.assertRaises(ValidationError):
            low_review.full_clean()

        high_review = Review(dish=self.dish, user=self.user, rating=6, text="Забагато")
        with self.assertRaises(ValidationError):
            high_review.full_clean()

    def test_unique_review_per_user_and_dish(self):
        Review.objects.create(dish=self.dish, user=self.user, rating=4, text="Перший відгук")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(dish=self.dish, user=self.user, rating=5, text="Дублікат")

        second = Review.objects.create(
            dish=self.dish, user=self.other_user, rating=5, text="Відгук іншого гостя"
        )
        self.assertEqual(Review.objects.filter(dish=self.dish).count(), 2)
        self.assertEqual(second.rating, 5)

    def test_add_review_view_moderation_and_duplicate_block(self):
        url = reverse("add_review", args=[self.dish.id])

        # Анонім перенаправляється на логін
        resp_anon = self.client.post(url, {"rating": 5, "text": "Супер"})
        self.assertEqual(resp_anon.status_code, 302)

        # Авторизований користувач додає відгук (він чекає модерації)
        self.client.force_login(self.user)
        resp = self.client.post(url, {"rating": 5, "text": "Смачний грибний суп"})
        self.assertRedirects(resp, reverse("dish_detail", args=[self.dish.pk]))

        review = Review.objects.get(dish=self.dish, user=self.user)
        self.assertFalse(review.is_approved)

        # Несхвалений відгук не видно на сторінці страви
        detail_before = self.client.get(reverse("dish_detail", args=[self.dish.pk]))
        self.assertNotContains(detail_before, "Смачний грибний суп")

        # Повторний відгук від того ж користувача не створює дубля
        self.client.post(url, {"rating": 3, "text": "Ще один відгук"})
        self.assertEqual(Review.objects.filter(dish=self.dish, user=self.user).count(), 1)

        # Після схвалення адміністратором відгук з'являється на сторінці страви
        review.is_approved = True
        review.save()
        detail_after = self.client.get(reverse("dish_detail", args=[self.dish.pk]))
        self.assertContains(detail_after, "Смачний грибний суп")

    def test_add_review_to_unavailable_dish_only_for_staff(self):
        url = reverse("add_review", args=[self.unavailable_dish.id])
        payload = {"rating": 4, "text": "Відгук на страву"}

        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url, payload).status_code, 404)

        self.client.force_login(self.staff)
        resp = self.client.post(url, payload)
        self.assertRedirects(resp, reverse("dish_detail", args=[self.unavailable_dish.pk]))
        self.assertTrue(Review.objects.filter(dish=self.unavailable_dish, user=self.staff).exists())
