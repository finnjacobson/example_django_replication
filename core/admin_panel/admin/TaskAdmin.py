from django.contrib import admin
from django import forms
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


@admin.register(Category)
class CategoryAdmin(TreeAdmin):
    form = movenodeform_factory(Category)
    list_display = ("name",)
    search_fields = ("name",)
    inlines = [TaskInline]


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
