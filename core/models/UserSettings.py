from django.db import models
from django.contrib.auth.models import AbstractUser, User as DjangoAdminUser

from exchange.models import Contacts_Prop


class User_Settings(models.Model):
    user = models.ForeignKey(DjangoAdminUser, on_delete=models.CASCADE)
    contact_prop = models.ForeignKey(Contacts_Prop, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    visible = models.BooleanField(default=True)

    class Meta:
        unique_together = ('user', 'contact_prop')
        ordering = ['order']

    def __str__(self):
        return f"{self.user.username} - {self.contact_prop.property_name}: {'Visible' if self.visible else 'Hidden'}"
