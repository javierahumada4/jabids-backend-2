from django.contrib import admin
from .models import Auction, Bid, Category, CustomUser, Coment, Rating
# Register your models here.

admin.site.register(Auction)
admin.site.register(Bid)
admin.site.register(Category)
admin.site.register(CustomUser)
admin.site.register(Coment)
admin.site.register(Rating)
