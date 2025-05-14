from django.db import models


class Industry(models.Model):
    industry_code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name
