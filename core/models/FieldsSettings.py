from django.db import models
from django.contrib.auth.models import User as DjangoAdminUser


class Fields_Settings(models.Model):
    user = models.OneToOneField(DjangoAdminUser, on_delete=models.CASCADE)
    fields = models.JSONField()

    def __str__(self):
        return self.user.username
