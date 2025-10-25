from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from actions.models import ActionTypeChoice
from portfolios.view_mixins import BasePortfolioViewMixin
from django.utils.translation import gettext_lazy as _


class ActionTypeListAPIView(BasePortfolioViewMixin, ListAPIView):
    def get(self, request, *args, **kwargs):
        result = {
            action_type.value: _(action_type.label) for action_type in ActionTypeChoice
        }
        return Response(result)
