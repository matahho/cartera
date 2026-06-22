from django.contrib.auth.models import AbstractUser, AnonymousUser
from django.db import models
from model_utils.models import TimeStampedModel


class User(AbstractUser, TimeStampedModel):
    enigma_id = models.BigIntegerField(primary_key=True)
    name = models.CharField(max_length=120, null=True, blank=True)

    def __str__(self):
        return f'enigma_id: {self.enigma_id} -- name: {self.name}'


class EnigmaUser(AnonymousUser):
    pass
