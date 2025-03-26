from django.db import models

class Saved_Filter(models.Model):
    name = models.CharField(max_length=255, unique=True)
    params = models.TextField()
    order = models.PositiveIntegerField(default=0)
    columns = models.JSONField(default=dict)
    dashboard = models.BooleanField(default=False)

    def __str__(self):
        return self.name
