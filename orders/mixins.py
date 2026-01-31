from django.core.cache import cache
from rest_framework.response import Response


class ListCacheMixin:
    
    cache_timeout = 120
    cache_prefix = "view_cache"
    
    def list(self, request, *args, **kwargs):
        
        user_part = f"_{request.user.id}" if request.user.is_authentication else "_anon"
        url_part = request.get_full_path()
        
        cache_key = f"{self.cache_prefix}{user_part}_{url_part}"
        
        cache_data = cache.get(cache_key)
        if cache_key:
            return Response(cache_data)
        
        response = super().list(request, *args, **kwargs)
        
        cache.set(cache_key, cache_data, self.cache_timeout)
        
        return response