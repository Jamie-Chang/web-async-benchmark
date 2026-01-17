import os
from django.http import HttpResponse

from .models import Quote


if os.environ.get("DJANGO_ASYNC_VIEW") in ("true", "True", "1"):

    async def quote(request):
        quote = await Quote.objects.order_by("?").select_related("author").afirst()
        assert quote
        return HttpResponse(f"{quote.quote_text}\n\n--{quote.author.name}")

    async def index(request):
        return HttpResponse("Hello, world. This is the index.")
else:

    def quote(request):
        quote = Quote.objects.order_by("?").select_related("author").first()
        assert quote
        return HttpResponse(f"{quote.quote_text}\n\n--{quote.author.name}")

    def index(request):
        return HttpResponse("Hello, world. This is the index.")
