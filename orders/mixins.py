from django.core.cache import cache
from rest_framework.response import Response


class ListCacheMixin:
    
    cache_timeout = 120
    cache_prefix = "view_cache"
    
    def list(self, request, *args, **kwargs):

        user_part = f"_{request.user.id}" if request.user.is_authenticated else "_anon"
        url_part = request.get_full_path()
        
        cache_key = f"{self.cache_prefix}{user_part}_{url_part}"
        

        cache_data = cache.get(cache_key)
        

        if cache_data is not None:
            print("--- Serving from Cache ⚡ ---")
            return Response(cache_data)
        

        print("--- Cache Miss: Going to DB 🐢 ---")
        response = super().list(request, *args, **kwargs)
        

        cache.set(cache_key, response.data, self.cache_timeout)
        
        return response