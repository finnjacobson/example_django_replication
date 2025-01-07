from django.db import models
from django.db.models import Q
from django.utils.functional import cached_property

from privser.models.Contacts import Contacts
from privser.models.CustomFields import Custom_Fields


class Contacts_Parameters(models.Model):
    contacts = models.ForeignKey(Contacts, on_delete=models.CASCADE, related_name="parameters")
    contacts_parameters = models.OneToOneField(
        Custom_Fields, on_delete=models.SET_NULL, blank=True, null=True, related_name='contacts_privser_parameters'
    )
    name = models.CharField(max_length=255, blank=True, null=True) # тут name сложно убрать, апи присылает ключи как строки и каждый искать долго в таблице для поиска id и привязки
    value = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    @cached_property
    def custom_fields_privser_name(self):
        custom_fields_obj = Custom_Fields.objects.filter(
            Q(privser_id=self.name) | Q(privser_name=self.name)
        )
        if not custom_fields_obj.exists():
            return "None obj"
        elif custom_fields_obj.count() > 1:
            return "Multi obj"
        else:
            custom_fields_obj_first = custom_fields_obj.first()
        return custom_fields_obj_first.privser_name

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Parameters"
        verbose_name_plural = "Parameters"