from rest_framework import serializers
from .models import Auction, Category, Bid, Rating, Coment
from users.models import CustomUser
from django.utils import timezone
from datetime import timedelta
from django.db import models

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('name', )


class CategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BaseAuctionSerializer(serializers.ModelSerializer):
    creation_date = serializers.DateTimeField(
        format="%Y-%m-%d %H:%M:%S", read_only=True
    )
    closing_date = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    is_open = serializers.BooleanField(read_only=True)
    category = serializers.SlugRelatedField(
        queryset=Category.objects.all(), slug_field='name'
    )
    creator = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(), write_only=True
    )
    rating = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()

    def validate_closing_date(self, value):
        now = timezone.now()
        if value <= now:
            raise serializers.ValidationError("Closing date must be in the future.")
        if value < now + timedelta(days=15):
            raise serializers.ValidationError(
                "Closing date must be at least 15 days from now."
            )
        return value
    
    def get_rating(self, obj):
        avg = obj.ratings.aggregate(avg=models.Avg('value'))['avg']
        return round(avg or 1.0, 2)
    
    def get_price(self, obj):
        highest_bid = Bid.objects.filter(auction_id=obj).order_by('-price').first()
        if highest_bid:
            return highest_bid.price
        return obj.starting_price

    class Meta:
        model = Auction
        fields = '__all__'


class AuctionSerializer(BaseAuctionSerializer):
    class Meta:
        model = Auction
        fields = '__all__'
        read_only_fields = ('creation_date', 'is_open', 'id')


class AuctionDetailSerializer(BaseAuctionSerializer):
    class Meta:
        model = Auction
        fields = '__all__'
        read_only_fields = ('creation_date', 'is_open', 'id')


class BidSerializer(serializers.ModelSerializer):
    bidder_name = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(), write_only=True
    )
    auction_id = serializers.PrimaryKeyRelatedField(
        queryset=Auction.objects.all(), write_only=True
    )

    class Meta:
        model = Bid
        fields = '__all__'
        read_only_fields = ('creation_date', 'bidder_name', 'auction_id')

    def validate(self, data):
        price = data.get('price')
        auction = data.get('auction_id')
        auction_id = auction.id if auction else None
        if auction_id is None:
            raise serializers.ValidationError({"auction_id": "Auction ID is required."})

        if price is None or price <= 0:
            raise serializers.ValidationError({"price": "Price must be greater than 0."})

        try:
            auction = Auction.objects.get(id=auction_id)
        except Auction.DoesNotExist:
            raise serializers.ValidationError({"auction_id": "Auction does not exist."})

        if not auction.is_open:
            raise serializers.ValidationError({"auction_id": "Auction is closed. Cannot place a bid."})

        highest_bid = Bid.objects.filter(auction_id=auction).order_by('-price').first()

        if highest_bid and price <= highest_bid.price:
            raise serializers.ValidationError({"price": "Bid must be higher than the current highest bid."})

        return data

class RatingSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())
    auction = serializers.PrimaryKeyRelatedField(queryset=Auction.objects.all())

    class Meta:
        model = Rating
        fields = "__all__"
        read_only_fields = ('id', 'user', 'auction')

class ComentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())
    auction = serializers.PrimaryKeyRelatedField(queryset=Auction.objects.all())

    class Meta:
        model = Coment
        fields = "__all__"
        read_only_fields = ('id', 'user', 'auction')