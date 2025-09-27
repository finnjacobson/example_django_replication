from django.contrib import admin
from django import forms
from django.db.models import Q, F, Count
from django.utils.html import format_html
from treebeard.admin import TreeAdmin
from treebeard.forms import movenodeform_factory

from core.models import Task, Category


class TaskInline(admin.TabularInline):
    model = Task
    autocomplete_fields = ("completed_by",)
    raw_id_fields = ("completed_by",)
    fields = (
        "name",
        "quantity",
        "time",
        "completed_by",
        "status",
        "created_at"
    )
    readonly_fields = ("created_at",)
    extra = 0
    show_change_link = True
    ordering = ("-created_at",)


class CategoryTreeFilter(admin.SimpleListFilter):
    title = "Category (tree)"
    parameter_name = "category_tree"

    def lookups(self, request, model_admin):
        def walk(nodes, prefix=""):
            for n in nodes:
                yield (str(n.pk), f"{prefix}{n.name}")
                yield from walk(n.get_children().order_by("path"), prefix + "— ")

        return list(walk(Category.get_root_nodes().order_by("path")))

    def queryset(self, request, queryset):
        v = self.value()
        if not v:
            return queryset
        try:
            node = Category.objects.get(pk=v)
        except Category.DoesNotExist:
            return queryset.none()
        descendant_ids = list(node.get_descendants().values_list("pk", flat=True))
        ids = descendant_ids + [node.pk]
        return queryset.filter(category_id__in=ids)


class CategoryChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f'{"— " * (obj.get_depth() - 1)}{obj.name}'


class TaskForm(forms.ModelForm):
    category = CategoryChoiceField(
        queryset=Category.objects.all().order_by("path"), required=False
    )

    class Meta:
        model = Task
        fields = "__all__"


class TaskStatusFilter(admin.SimpleListFilter):
    title = "Task status"
    parameter_name = "task_status"

    def lookups(self, request, model_admin):
        # prefer choices if field declared with choices
        try:
            choices = dict(Task._meta.get_field("status").choices)
            return [(k, v) for k, v in choices.items()]
        except Exception:
            # fallback: distinct values from DB (may be slower)
            vals = Task.objects.order_by().values_list("status", flat=True).distinct()
            return [(v, v) for v in vals if v is not None]

    def queryset(self, request, queryset):
        # фильтрация категорий по наличию тасков с этим статусом делаем в get_queryset админа
        return queryset


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_per_page = 50
    form = TaskForm

    autocomplete_fields = ("completed_by",)
    raw_id_fields = ("completed_by",)

    list_display = (
        "name",
        "category",
        "quantity",
        "time",
        "completed_by",
        "status",
        "created_at"
    )
    list_filter = (
        CategoryTreeFilter,
        ("completed_by", admin.RelatedOnlyFieldListFilter),
        "status",
    )
    search_fields = (
        "name",
        "notes"
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"


@admin.register(Category)
class CategoryAdmin(TreeAdmin):
    form = movenodeform_factory(Category)
    list_display = ("indented_name_with_count",)
    search_fields = ("name",)
    inlines = [TaskInline]
    list_filter = (TaskStatusFilter,)

    # class Media:
    #     css = {"all": ("core/css/category_admin.css",)}
    #     js = ()

    def get_queryset(self, request):
        """
        Аннотируем queryset полем tasks_count — количество тасков, соответствующих
        выбранному фильтру статуса. Считаем таски из поддерева (path startswith).
        """
        qs = super().get_queryset(request).order_by("path")
        status = request.GET.get("task_status")

        # базовый фильтр: таски, у которых category.path начинается с path текущей категории
        subtree_condition = Q(tasks__category__path__startswith=F("path"))

        if status:
            condition = subtree_condition & Q(tasks__status=status)
        else:
            condition = subtree_condition

        # distinct=True чтобы избежать дублирования при сложных join'ах
        qs = qs.annotate(tasks_count=Count("tasks", filter=condition, distinct=True))
        return qs

    def indented_name_with_count(self, obj):
        """
        Возвращаем имя (отступ через CSS) + количество тасков в скобках.
        Количество берём из аннотации tasks_count.
        """
        count = getattr(obj, "tasks_count", 0) or 0
        # отображаем ноль как 0, не как None
        return format_html(
            '<span class="category-name depth-{}">{}</span> <span style="color:#666">({})</span>',
            max(obj.get_depth() - 1, 0),
            obj.name,
            count,
        )

    indented_name_with_count.short_description = "Category (tasks)"
    indented_name_with_count.admin_order_field = "tasks_count"
