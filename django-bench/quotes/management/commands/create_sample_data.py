from django.core.management.base import BaseCommand
from quotes.models import Author, Quote
import random


class Command(BaseCommand):
    help = "Create 100 authors each with 1000 quotes"

    def handle(self, *args, **options):
        self.stdout.write("Creating 100 authors with 1000 quotes each...")

        # Clear existing data
        Quote.objects.all().delete()
        Author.objects.all().delete()

        authors = []
        for i in range(100):
            author = Author(name=f"Author {i + 1}")
            authors.append(author)

        # Bulk create authors
        Author.objects.bulk_create(authors)
        self.stdout.write(f"Created {len(authors)} authors")

        # Create quotes
        quote_templates = [
            "The only way to do great work is to love what you do.",
            "Innovation distinguishes between a leader and a follower.",
            "Life is what happens when you're busy making other plans.",
            "The future belongs to those who believe in the beauty of their dreams.",
            "It is during our darkest moments that we must focus to see the light.",
            "The way to get started is to quit talking and begin doing.",
            "Don't watch the clock; do what it does. Keep going.",
            "You miss 100% of the shots you don't take.",
            "Whether you think you can, or you think you can't – you're right.",
            "The best time to plant a tree was 20 years ago. The second best time is now.",
        ]

        # Batch quotes for efficiency
        batch_size = 1000
        all_quotes = []

        for author in Author.objects.all():
            for j in range(1000):
                quote_text = f"{random.choice(quote_templates)} (Quote {j + 1})"
                quote = Quote(author=author, quote_text=quote_text)
                all_quotes.append(quote)

                if len(all_quotes) >= batch_size:
                    Quote.objects.bulk_create(all_quotes)
                    self.stdout.write(f"Created {len(all_quotes)} quotes...")
                    all_quotes = []

        # Create remaining quotes
        if all_quotes:
            Quote.objects.bulk_create(all_quotes)

        total_quotes = Quote.objects.count()
        self.stdout.write(
            f"Successfully created 100 authors with 1000 quotes each (total: {total_quotes} quotes)"
        )
