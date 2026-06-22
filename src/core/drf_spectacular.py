from drf_spectacular.contrib.rest_framework_dataclasses import (
    OpenApiDataclassSerializerExtensions,
)
from drf_spectacular.contrib.rest_framework_simplejwt import SimpleJWTScheme


class SimpleJWTTokenUserScheme(SimpleJWTScheme):
    target_class = 'accounts.auth.CarteraJWTAuth'


class UniqueDataclassSerializerExtension(OpenApiDataclassSerializerExtensions):
    target_class = 'rest_framework_dataclasses.serializers.DataclassSerializer'
    priority = 100

    def get_name(self):
        dataclass_name = self.target.Meta.dataclass.__name__
        return f'{self.target.__class__.__name__}_{dataclass_name}'
