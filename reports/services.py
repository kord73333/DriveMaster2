"""Формирование xlsx-файла по выбранным таблицам и полям."""
import re
from datetime import datetime
from io import BytesIO

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter


def _cell(value):
    """Подготовка значения для Excel."""
    if isinstance(value, datetime) and timezone.is_aware(value):
        return timezone.make_naive(value)     # openpyxl не умеет tz-aware даты
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@"):
        return "'" + value                    # защита от formula injection в Excel
    return value


def _sheet_title(label, used):
    """Имя листа: до 31 символа, без запрещённых символов, уникальное."""
    title = re.sub(r"[\[\]:*?/\\]", " ", label)[:31] or "Лист"
    base, i = title, 2
    while title in used:
        title = f"{base[:28]}_{i}"
        i += 1
    used.add(title)
    return title


def build_workbook(selection, registry):
    """selection: {ключ_таблицы: [имена_полей]}. Возвращает байты xlsx."""
    wb = Workbook()
    wb.remove(wb.active)
    used = set()
    for key, attnames in selection.items():
        info = registry[key]
        labels = {f["name"]: f["label"] for f in info["fields"]}
        ws = wb.create_sheet(_sheet_title(info["label"], used))
        ws.append([labels[a] for a in attnames])
        for c in ws[1]:
            c.font = Font(bold=True)
        # attnames уже проверены по белому списку, values_list строит параметризованный запрос
        for row in info["model"].objects.order_by("pk").values_list(*attnames):
            ws.append([_cell(v) for v in row])
        for idx, attname in enumerate(attnames, start=1):
            width = max([len(str(labels[attname]))] + [len(str(c.value or "")) for c in ws[get_column_letter(idx)][1:200]])
            ws.column_dimensions[get_column_letter(idx)].width = min(width + 2, 50)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
