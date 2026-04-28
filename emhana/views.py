from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Sum, F
from django.utils import timezone
from django.core.paginator import Paginator
from datetime import timedelta
import json

# Импортируем модели
from .models import Sale, Product, Category


# --- АВТОРИЗАЦИЯ ---
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('pharmacy:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('pharmacy:login')


# --- ДАШБОРД (АНАЛИТИКА) ---
@login_required
def dashboard_view(request):
    # 1. Линейный график: Динамика спроса за 14 дней
    two_weeks_ago = timezone.now().date() - timedelta(days=14)
    daily_sales = Sale.objects.filter(sale_date__gte=two_weeks_ago) \
        .values('sale_date') \
        .annotate(total_qty=Sum('quantity')) \
        .order_by('sale_date')

    dates, counts = [], []
    for obj in daily_sales:
        d = obj['sale_date']
        dates.append(d.strftime('%d.%m.%Y') if hasattr(d, 'strftime') else str(d))
        counts.append(obj['total_qty'])

    # 2. Анализ остатков по категориям с цветами
    CHART_COLORS = ['#36A2EB', '#FF6384', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40']
    stock_qs = Category.objects.annotate(total_stock=Sum('products__stock_quantity')) \
        .values('name', 'total_stock')

    labels = [item['name'] for item in stock_qs]
    values = [item['total_stock'] or 0 for item in stock_qs]
    background_colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(labels))]

    # 3. Виджеты и Сезонная аналитика
    today = timezone.now().date()
    today_revenue = Sale.objects.filter(sale_date=today).aggregate(total=Sum('total_amount'))['total'] or 0
    low_stock_count = Product.objects.filter(stock_quantity__lt=10).count()

    # Та самая бизнес-логика для сезонных товаров
    seasonal_alerts = Product.objects.filter(
        is_seasonal=True,
        stock_quantity__lt=20
    ).select_related('category')

    context = {
        'dates_json': json.dumps(dates),
        'counts_json': json.dumps(counts),
        'stock_labels_json': json.dumps(labels),
        'stock_values_json': json.dumps(values),
        'stock_colors_json': json.dumps(background_colors),
        'today_revenue': today_revenue,
        'low_stock_count': low_stock_count,
        'seasonal_alerts': seasonal_alerts,
    }
    return render(request, 'dashboard.html', context)

# --- СПИСОК ПРОДАЖ ---
@login_required
def sales_list_view(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category_id')
    seasonal_filter = request.GET.get('is_seasonal')

    sales = Sale.objects.select_related('product', 'product__category').all().order_by('-sale_date')

    if query:
        sales = sales.filter(product__name__icontains=query)
    if category_filter:
        sales = sales.filter(product__category_id=category_filter)
    if seasonal_filter == '1':
        sales = sales.filter(product__is_seasonal=True)

    paginator = Paginator(sales, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'partials/sales_table_rows.html', {'page_obj': page_obj})

    categories = Category.objects.all()
    return render(request, 'sales_list.html', {
        'page_obj': page_obj,
        'categories': categories
    })


# --- РЕГИСТРАЦИЯ ПРОДАЖИ ---
@login_required
def sale_create_view(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        qty = int(request.POST.get('quantity'))
        product = Product.objects.get(id=product_id)

        Sale.objects.create(
            product=product,
            quantity=qty,
            sale_date=timezone.now().date()
        )

        product.stock_quantity -= qty
        product.save()
        return redirect('pharmacy:sales_list')

    products = Product.objects.filter(stock_quantity__gt=0)
    return render(request, 'sale_create.html', {'products': products})