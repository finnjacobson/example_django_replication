from django.db import models

def default_columns():
    return ["Email", "job_title", "phone", "Dispatch Call Status"]
class Saved_Filter(models.Model):
    name = models.CharField(max_length=255, unique=True)
    params = models.TextField()
    order = models.PositiveIntegerField(default=0)
    columns = models.JSONField(default=default_columns)
    dashboard = models.BooleanField(default=False)

    def __str__(self):
        return self.name
