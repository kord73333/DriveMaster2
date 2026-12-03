"""Страница администратора: выбор таблиц и столбцов -> скачивание xlsx."""
from django.contrib import admin, messages
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from .registry import get_registry
from .services import build_workbook

XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@staff_member_required  # только администратор/сотрудник; остальных перенаправит на вход в админку
def report_export(request):
    registry = get_registry()
    context = {**admin.site.each_context(request), "title": "Выгрузка отчёта в Excel",
               "tables": list(registry.values())}

    if request.method == "POST":
        selection, errors = {}, []
        for key in request.POST.getlist("tables"):
            if key not in registry:            # неизвестная таблица — игнорируем
                continue
            allowed = {f["name"] for f in registry[key]["fields"]}
            # оставляем только поля из белого списка, сохраняя порядок столбцов в модели
            chosen = [f["name"] for f in registry[key]["fields"]
                      if f["name"] in set(request.POST.getlist(f"fields__{key}")) & allowed]
            if chosen:
                selection[key] = chosen
            else:
                errors.append(f"Для таблицы «{registry[key]['label']}» не выбрано ни одного поля.")
        if not selection:
            errors.append("Выберите хотя бы одну таблицу и поля.")
        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "reports/export.html", context)

        data = build_workbook(selection, registry)
        filename = f"drivemaster_report_{timezone.localtime():%Y%m%d_%H%M%S}.xlsx"
        response = HttpResponse(data, content_type=XLSX_MIME)
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    return render(request, "reports/export.html", context)
