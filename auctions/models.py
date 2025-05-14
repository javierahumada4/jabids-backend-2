from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from users.models import CustomUser
from typing import Optional


class Category(models.Model):
    name: str = models.CharField(max_length=100, unique=True, blank=True)

    class Meta:
        ordering: tuple = ('id',)

    def __str__(self) -> str:
        return self.name


class Auction(models.Model):
    title: str = models.CharField(max_length=150)
    description: str = models.TextField()
    creation_date: timezone.datetime = models.DateTimeField(
        auto_now_add=True, editable=False
    )
    closing_date: timezone.datetime = models.DateTimeField()
    thumbnail: Optional[str] = models.URLField(max_length=200, blank=True)
    starting_price: models.DecimalField = models.DecimalField(
        max_digits=10, decimal_places=2
    )
    stock: int = models.IntegerField(validators=[MinValueValidator(1)])
    category: Category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='auctions'
    )
    brand: str = models.CharField(max_length=100)
    creator: CustomUser = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='auctions'
    )

    @property
    def is_open(self) -> bool:
        return self.closing_date > timezone.now()
    
    @property
    def rating(self):
        return self.ratings.aggregate(avg=models.Avg('value'))['avg'] or 1.0
    
    @property
    def price(self):
        highest_bid = Bid.objects.filter(auction_id=self).order_by('-price').first()
        if highest_bid:
            return highest_bid.price
        return self.starting_price

    class Meta:
        ordering: tuple = ('id',)

    def __str__(self) -> str:
        return self.title


class Bid(models.Model):
    price: models.DecimalField = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    creation_date: timezone.datetime = models.DateTimeField(auto_now_add=True)
    bidder_name: CustomUser = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='bids'
    )
    auction_id: Auction = models.ForeignKey(
        Auction, on_delete=models.CASCADE, related_name='bids'
    )

    class Meta:
        ordering: tuple = ('price',)
        unique_together: tuple = ('price', 'bidder_name', 'auction_id')

    def __str__(self) -> str:
        return f"Bid {self.id} for auction {self.auction_id.id} by {self.bidder_name.username}"
    
class Rating(models.Model):
    value = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='ratings')
    auction = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name='ratings')

    class Meta:
        unique_together = ('user', 'auction')
        ordering = ['auction']

    def __str__(self):
        return f"Rating {self.value} by {self.user.username} for {self.auction.title}"

class Coment(models.Model):
    title: str = models.CharField(max_length=150)
    text: str = models.TextField()
    creation_date: timezone.datetime = models.DateTimeField(auto_now_add=True)
    last_update: timezone.datetime = models.DateTimeField(auto_now=True)
    
    user: CustomUser = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='comments'
    )
    auction: Auction = models.ForeignKey(
        Auction, on_delete=models.CASCADE, related_name='comments'
    )

    class Meta:
        ordering: tuple = ('creation_date',)

    def __str__(self) -> str:
        return f"Comment by {self.user.username} on {self.auction.title}"