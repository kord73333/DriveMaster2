"""Представления. Все запросы к БД идут через ORM (параметризованные запросы -> нет SQL-инъекций)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView

from .forms import RequestForm
from .models import Car, Category, News, Service, ServiceRequest


def home(request):
    """Главная: последние автомобили и новости (доступна гостям)."""
    return render(request, "shop/home.html", {
        "cars": Car.objects.filter(is_published=True).select_related("category")[:3],
        "news": News.objects.filter(is_published=True)[:3],
    })


class CatalogView(ListView):
    """Каталог с поиском и фильтром по категории (доступен гостям)."""
    template_name = "shop/catalog.html"
    context_object_name = "cars"
    paginate_by = 6

    def get_queryset(self):
        qs = Car.objects.filter(is_published=True).select_related("category")
        q = self.request.GET.get("q", "").strip()
        if q:
            # ORM экранирует значение — SQL-инъекция через строку поиска невозможна
            qs = qs.filter(Q(name__icontains=q) | Q(brand__icontains=q))
        cat = self.request.GET.get("category", "")
        if cat.isdigit():  # принимаем только число
            qs = qs.filter(category_id=int(cat))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx.update(categories=Category.objects.all(), q=self.request.GET.get("q", ""),
                   current_category=self.request.GET.get("category", ""), qs=params.urlencode())
        return ctx


class CarDetailView(DetailView):
    template_name = "shop/car_detail.html"
    context_object_name = "car"
    queryset = Car.objects.filter(is_published=True).select_related("category")


class ServiceListView(ListView):
    template_name = "shop/services.html"
    context_object_name = "services"
    model = Service


class NewsListView(ListView):
    template_name = "shop/news_list.html"
    context_object_name = "news"
    paginate_by = 6
    queryset = News.objects.filter(is_published=True).select_related("author")


class NewsDetailView(DetailView):
    template_name = "shop/news_detail.html"
    context_object_name = "item"
    queryset = News.objects.filter(is_published=True).select_related("author")


def contacts(request):
    return render(request, "shop/contacts.html")


@login_required  # гость будет перенаправлен на страницу входа
def request_new(request):
    """Создание заявки (только для зарегистрированных). Объект берём из GET-параметра ?car= / ?service=."""
    car = service = None
    car_id, service_id = request.GET.get("car", ""), request.GET.get("service", "")
    if car_id.isdigit():
        car = Car.objects.filter(pk=int(car_id), is_published=True).first()
    if service_id.isdigit():
        service = Service.objects.filter(pk=int(service_id)).first()
    if not car and not service:
        messages.error(request, "Выберите автомобиль или услугу.")
        return redirect("catalog")

    # Пользователя и объект подставляем в instance ДО валидации (их нет в полях формы,
    # а ServiceRequest.clean() проверяет, что указан автомобиль или услуга)
    instance = ServiceRequest(user=request.user, car=car, service=service)
    form = RequestForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Заявка отправлена. Мы свяжемся с вами.")
        return redirect("my_requests")
    return render(request, "shop/request_form.html", {"form": form, "car": car, "service": service})


@login_required
def my_requests(request):
    """Список заявок текущего пользователя (чужие заявки увидеть нельзя)."""
    items = ServiceRequest.objects.filter(user=request.user).select_related("car", "service")
    return render(request, "shop/my_requests.html", {"items": items})
