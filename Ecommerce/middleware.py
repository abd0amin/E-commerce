import json
from django.core.cache import cache
from django.http import JsonResponse

class IdempotencyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method not in ['POST', 'PATCH']:
            return self.get_response(request)


        key = request.headers.get('X-Idempotency-Key')
        if not key:

            return self.get_response(request)


        cache_key = f"idempotency_{key}"
        cached_response = cache.get(cache_key)

        if cached_response:

            response = JsonResponse(cached_response['data'], status=cached_response['status'], safe=False)
            response['X-Result-From-Cache'] = 'True'
            return response


        response = self.get_response(request)


        if 200 <= response.status_code < 300:

            try:
                if hasattr(response, 'rendered_content'):
                    content = response.rendered_content
                else:
                    content = response.content
                
                data = json.loads(content)
            except (ValueError, TypeError):
                data = str(content)

            cache_data = {
                'status': response.status_code,
                'data': data
            }

            cache.set(cache_key, cache_data, timeout=86400)

        return response
        
