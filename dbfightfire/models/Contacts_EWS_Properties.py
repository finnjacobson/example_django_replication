from django.db import models
import json

class Contacts_EWS_Properties(models.Model):
    TYPE_CHOICES = [
        ('String', 'String'),
        ('SystemTime', 'SystemTime'),
    ]
    property_name = models.CharField(max_length=255, unique=True)
    property_type = models.CharField(choices=TYPE_CHOICES, max_length=50)
    property_tag = models.CharField(max_length=50, blank=True, null=True)
    property_set_id = models.CharField(max_length=100, blank=True, null=True)
    visibility = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    # def get_property_for_ews(self):
    #     string_fields = {field.name: getattr(self, field.name) for field in self._meta.fields if
    #                      self.visibility == True}
    #
    #     return json.dumps(string_fields, ensure_ascii=False, indent=4)

    # def to_json(self):
    #     string_fields = {field.name: getattr(self, field.name) for field in self._meta.fields if
    #                      isinstance(field, (models.CharField, models.TextField))}
    #
    #     return json.dumps(string_fields, ensure_ascii=False, indent=4)

    def __str__(self):
        return self.property_name
        # return self.to_json()

    class Meta:
        verbose_name = 'Contact EWS Property'  # Единственное число
        verbose_name_plural = 'Contacts EWS Properties'  # Множественное число
    '''
    def __str__(self):
        # return json.dumps(self.properties, ensure_ascii=False)
        return f"{self.property_name}: {self.property_value}"
    '''