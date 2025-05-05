from django.db import models
from django.utils.html import format_html

from core.utils import model_directory_path_photo
from company.models import Employees


class Employees_Pictures(models.Model):
    employee = models.ForeignKey(
        Employees,
        on_delete=models.CASCADE,
        related_name="employees_pictures_entries",
        db_index=True,
        db_constraint=False,
        db_column="employees_id"
    )
    photo_exchange = models.ImageField(upload_to=model_directory_path_photo, blank=True, null=True, verbose_name="Photo exc")
    photo_privser_cropped_picture_for_red_card = models.ImageField(upload_to=model_directory_path_photo, blank=True, null=True, verbose_name="Photo priv cropped picture for red card")
    photo_privser_passport_picture = models.ImageField(upload_to=model_directory_path_photo, blank=True, null=True, verbose_name="Photo priv passport")
    photo_privser_picture_at_field_training = models.ImageField(upload_to=model_directory_path_photo, blank=True, null=True, verbose_name="Photo priv picture at field training")

    def __str__(self):
        return ""

    class Meta:
        verbose_name = "Photo"
        verbose_name_plural = "Photos"

    def photo_exchange_preview(self):
        if self.photo_exchange:
            return format_html('<img class="img-click" src="{}" style="height: 150px;" />', self.photo_exchange.url)
        return format_html('<div class="img-click">No Image</div>')

    photo_exchange_preview.short_description = "Photo exchange"

    def photo_privser_cropped_picture_for_red_card_preview(self):
        if self.photo_privser_cropped_picture_for_red_card:
            return format_html('<img class="img-click" src="{}" style="height: 150px;" />', self.photo_privser_cropped_picture_for_red_card.url)
        from django.urls import reverse
        from urllib.parse import urlencode
        url_edit = reverse("pictures_cropped_edit") + "?" + urlencode({"id": str(self.id)})
        return format_html("<a href='{}' target='_blank' rel='noreferrer noopener'>{}</a>", url_edit, "Create Photo")

    photo_privser_cropped_picture_for_red_card_preview.short_description = "Photo priv cropped picture for red card"

    def photo_privser_passport_picture_preview(self):
        if self.photo_privser_passport_picture:
            return format_html('<img class="img-click" src="{}" style="height: 150px;" />', self.photo_privser_passport_picture.url)
        return format_html('<div class="img-click">No Image</div>')

    photo_privser_passport_picture_preview.short_description = "Photo priv passport"

    def photo_privser_picture_at_field_training_preview(self):
        if self.photo_privser_picture_at_field_training:
            return format_html('<img class="img-click" src="{}" style="height: 150px;" />', self.photo_privser_picture_at_field_training.url)
        return format_html('<div class="img-click">No Image</div>')

    photo_privser_picture_at_field_training_preview.short_description = "Photo priv picture at field training"
