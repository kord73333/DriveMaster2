// Логика страницы выгрузки: показываем поля таблицы только когда таблица отмечена.
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.rep-table').forEach(function (box) {
    var toggle = box.querySelector('.rep-table-toggle');
    var fields = box.querySelector('.rep-fields');
    function sync() {
      fields.hidden = !toggle.checked;
      fields.querySelectorAll('input').forEach(function (i) { i.disabled = !toggle.checked; });
    }
    toggle.addEventListener('change', sync);
    sync();
    function setAll(value) {
      fields.querySelectorAll('input[type=checkbox]').forEach(function (i) { i.checked = value; });
    }
    box.querySelector('.rep-all').addEventListener('click', function (e) { e.preventDefault(); setAll(true); });
    box.querySelector('.rep-none').addEventListener('click', function (e) { e.preventDefault(); setAll(false); });
  });
});
