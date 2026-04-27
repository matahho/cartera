from django.db import models


class SahraSecurityMap(models.Model):
    security_name = models.CharField(max_length=255, unique=True)

    security = models.ForeignKey('securities.Security', on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = 'Sahra Security Name Mappings'
