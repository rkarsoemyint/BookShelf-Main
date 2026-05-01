from django.core.management.base import BaseCommand
from app.models import Book, Category  # Category ကိုပါ Import လုပ်ပါ
import random

class Command(BaseCommand):
    help = 'နမူနာ စာအုပ်ဒေတာများ ထည့်သွင်းရန်'

    def handle(self, *args, **kwargs):
        # ၁။ Category များကို အရင်ဖန်တီးပါ (မရှိသေးရင် ဆောက်မယ်၊ ရှိပြီးသားဆိုရင် ယူသုံးမယ်)
        cat_names = ["နည်းပညာ", "ရသစာပေ", "ဗဟုသုတ", "သမိုင်း"]
        categories = []
        for name in cat_names:
            cat, created = Category.objects.get_or_create(name=name)
            categories.append(cat)

        titles = [
            "မြန်မာ့သမိုင်းအကျဉ်း", "Python နဲ့ AI လေ့လာစို့", "အောင်မြင်မှု၏ လျှို့ဝှက်ချက်", 
            "ကမ္ဘာကျော် ဝတ္ထုတိုများ", "စိတ်ဓာတ်ခွန်အားပေးစာစုများ", "ခရီးသွားမှတ်တမ်း",
            "စီးပွားရေးအတွေးအခေါ်", "ကျန်းမာရေးနှင့် အစားအသောက်", "ကွန်ပျူတာ အခြေခံ",
            "ဘာသာစကား လေ့လာမှု", "သိပ္ပံနှင့် နည်းပညာ", "ကဗျာပေါင်းချုပ်"
        ]
        authors = ["ဦးလှ", "ဒေါ်မြ", "မောင်ကျော်", "မသီတာ", "Dr. Aung", "Admin K"]
        
        self.stdout.write("စာအုပ်များ ထည့်သွင်းနေပါသည်...")

        # ၂။ စာအုပ်များကို Category နှင့်တကွ ဖန်တီးပါ
        for i in range(20):
            title = random.choice(titles) + f" (အတွဲ-{i+1})"
            Book.objects.create(
                title=title,
                category=random.choice(categories), # Category ကို Random ရွေးထည့်မယ်
                author=random.choice(authors),
                description=f"{title} အကြောင်း အသေးစိတ် ဖော်ပြချက် ဖြစ်ပါသည်။ ဤစာအုပ်သည် အလွန်ဖတ်ကောင်းပြီး ဗဟုသုတ များစွာ ရရှိနိုင်ပါသည်။",
                isbn=f"978-0-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
                rating=random.randint(3, 5),
                published_date="2024-01-01"
            )

        self.stdout.write(self.style.SUCCESS('နမူနာ စာအုပ် ၂၀ အုပ် အောင်မြင်စွာ ထည့်သွင်းပြီးပါပြီ!'))