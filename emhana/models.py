from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название препарата")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name="Категория")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена") # ПРОВЕРЬ ЭТУ СТРОКУ
    stock_quantity = models.IntegerField(default=0, verbose_name="Остаток на складе")
    is_seasonal = models.BooleanField(default=False, verbose_name="Сезонный товар")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Препарат"
        verbose_name_plural = "Препараты"

class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    sale_date = models.DateField(verbose_name="Дата продажи")
    quantity = models.IntegerField(verbose_name="Количество")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, editable=False, verbose_name="Сумма")

    def save(self, *args, **kwargs):
        # Автоматический расчет суммы при сохранении
        self.total_amount = self.product.price * self.quantity
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Продажа"
        verbose_name_plural = "Продажи"