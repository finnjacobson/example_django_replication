from django.db import models

class Sync(models.Model):
    class StatusCode(models.IntegerChoices):
        NEW = 0, "New"
        IN_PROGRESS = 1, "In Progress"
        COMPLETED = 5, "Completed"
        Ignore = 6, "Ignore"
        USER_NOT_FOUND = 9, "No Email in Exchange"
        CANCELED = 19, "Canceled"
        ERROR = 400, "Error"

    id = models.AutoField(primary_key=True)
    email = models.EmailField(max_length=100, blank=True, null=True)
    status_code = models.PositiveSmallIntegerField(choices=StatusCode, default=StatusCode.NEW)
    test = models.SmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email if self.email is not None else "None"

    class Meta:
        verbose_name = "Sync"
        verbose_name_plural = "Sync"