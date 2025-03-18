from django.db import models

class Saved_Filter(models.Model):
    name = models.CharField(max_length=255, unique=True)
    params = models.TextField()

    def __str__(self):
        return self.name
