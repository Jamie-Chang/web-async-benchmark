from django.db import models


# Create your models here.
class Author(models.Model):
    name = models.CharField()


class Quote(models.Model):
    author = models.ForeignKey("Author", on_delete=models.CASCADE)
    quote_text = models.CharField()
    views = models.IntegerField(default=0)
