import logging

logger = logging.getLogger('django')


def get_client_ip(request):
    return request.META.get('HTTP_TRUE_CLIENT_IP') or request.META.get('TRUE_CLIENT_IP')
