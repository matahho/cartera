import logging


logger = logging.getLogger('django')


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ipaddress = x_forwarded_for.split(',')[0].strip()
    else:
        ipaddress = request.META.get('REMOTE_ADDR')
    return ipaddress
