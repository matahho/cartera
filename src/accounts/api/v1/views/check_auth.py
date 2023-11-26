from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class CheckAuth(APIView):
    def post(self, request):
        return Response(status=status.HTTP_201_CREATED)
