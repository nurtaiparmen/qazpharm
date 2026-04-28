import random
from datetime import timedelta
from django.utils import timezone
from emhana.models import Product, Sale  # Замени emhana на название своего приложения


def generate_sales(n=1000):
    products = list(Product.objects.all())
    if not products:
        print("Ошибка: Сначала добавь хотя бы один товар в базу!")
        return

    now = timezone.now().date()
    sales_to_create = []

    for _ in range(n):
        product = random.choice(products)
        # Генерируем случайную дату за последние 30 дней
        random_days = random.randint(0, 30)
        sale_date = now - timedelta(days=random_days)

        # Случайное количество от 1 до 10
        quantity = random.randint(1, 10)

        # Создаем объект продажи (без сохранения в БД пока что)
        sale = Sale(
            product=product,
            sale_date=sale_date,
            quantity=quantity
        )
        # Сумма посчитается автоматически в методе save,
        # но для bulk_create нам нужно вызвать расчет вручную
        sale.total_amount = sale.product.price * sale.quantity
        sales_to_create.append(sale)

    # Массовое создание записей одним запросом (очень быстро)
    Sale.objects.bulk_create(sales_to_create)
    print(f"Успешно добавлено {n} записей о продажах!")


# Запуск функции
generate_sales(1000)