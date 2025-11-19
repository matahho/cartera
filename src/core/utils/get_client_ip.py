import logging


logger = logging.getLogger('django')


def get_client_ip(request):
    log_str = 'HTTP_X_FORWARDED_FOR: {} | REMOTE_ADDR: {} | HTTP_X_REAL_IP: {}'.format(
        request.META.get('HTTP_X_FORWARDED_FOR'),
        request.META.get('REMOTE_ADDR'),
        request.META.get('HTTP_X_REAL_IP'),
    )
    logger.exception(f'IPs in request header: {log_str}')
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')

    if x_forwarded_for:
        ipaddress = x_forwarded_for.split(',')[0].strip()
    else:
        ipaddress = request.META.get('REMOTE_ADDR')
    return ipaddress
