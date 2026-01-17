from django.apps import AppConfig
from psycopg_pool import ConnectionPool

class QuotesConfig(AppConfig):
    name = 'quotes'
