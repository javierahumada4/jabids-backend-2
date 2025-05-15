from datetime import datetime
from django.shortcuts import render
from rest_framework import generics, status
from .models import Auction, Category, Bid, Rating, Coment
from .serializers import (
    AuctionSerializer,
    AuctionDetailSerializer,
    CategorySerializer,
    BidSerializer,
    RatingSerializer,
    ComentSerializer,
)
from django.db.models import Q, Case, When
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import ValidationError
from django.db.models import OuterRef, Subquery, DecimalField, F
from django.db.models.functions import Coalesce
from rest_framework.response import Response
from .permissions import IsOwnerOrAdmin  # Your custom permission


class AuctionListCreateView(generics.ListCreateAPIView):
    serializer_class = AuctionSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_queryset(self):
        bids = Bid.objects.filter(auction_id=OuterRef('pk')).order_by('-price')
        queryset = Auction.objects.annotate(
            highest_bid=Subquery(bids.values('price')[:1]),
            annotated_price=Case(
                When(highest_bid__isnull=False, then=F('highest_bid')),
                default=F('starting_price'),
                output_field=DecimalField(),
            )
        )

        # Text filter
        text = self.request.query_params.get('text')
        if text:
            queryset = queryset.filter(
                Q(title__icontains=text) |
                Q(description__icontains=text)
            )

        # Category filter
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__name__icontains=category)

        # Price filters using annotated_price
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')

        if min_price:
            try:
                min_price = float(min_price)
                if min_price < 0:
                    raise ValidationError("Min price must be greater than or equal to 0.")
                queryset = queryset.filter(annotated_price__gte=min_price)
            except ValueError:
                raise ValidationError("Min price must be a number.")

        if max_price:
            try:
                max_price = float(max_price)
                if max_price < 0:
                    raise ValidationError("Max price must be greater than or equal to 0.")
                if min_price and max_price < float(min_price):
                    raise ValidationError("Max price must be greater than or equal to min price.")
                queryset = queryset.filter(annotated_price__lte=max_price)
            except ValueError:
                raise ValidationError("Max price must be a number.")

        return queryset

class AuctionDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AuctionDetailSerializer
    queryset = Auction.objects.all()


class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class BidListCreateView(generics.ListCreateAPIView):
    serializer_class = BidSerializer
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        else:
            return [AllowAny()]
        
    def get_queryset(self):
        auction_id = self.request.query_params.get('auction_id')
        queryset = Bid.objects.all()
        if auction_id:
            queryset = queryset.filter(auction_id=auction_id)
        return queryset


class BidDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Bid.objects.all()
    serializer_class = BidSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def update(self, request, *args, **kwargs):
        bid = self.get_object()
        auction = bid.auction_id

        if not auction.is_open:
            return Response({"detail": "Cannot edit bid. Auction is closed."},
                            status=status.HTTP_400_BAD_REQUEST)

        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        bid = self.get_object()
        auction = bid.auction_id

        if not auction.is_open:
            return Response({"detail": "Cannot delete bid. Auction is closed."},
                            status=status.HTTP_400_BAD_REQUEST)

        return super().destroy(request, *args, **kwargs)

class RatingListCreateView(generics.ListCreateAPIView):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        else:
            return [AllowAny()]

class RatingDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        else:
            return [AllowAny()]


class ComentListCreateView(generics.ListCreateAPIView):
    queryset = Coment.objects.all()
    serializer_class = ComentSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        else:
            return [AllowAny()]
        
    def get_queryset(self):
        queryset = Coment.objects.all()
        auction_id = self.request.query_params.get('auction_id')
        if auction_id:
            queryset = queryset.filter(auction=auction_id)
        return queryset
        
class ComentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Coment.objects.all()
    serializer_class = ComentSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # We update the date
        instance = self.get_object()
        instance.creation_date = datetime.now()
        instance.save()
        return super().post(request, *args, **kwargs)
    
class UserAuctionListView(generics.ListAPIView):
    serializer_class = AuctionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Auction.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(creator=user_id)
        return queryset
    
class UserBidListView(generics.ListAPIView):
    serializer_class = BidSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Bid.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(bidder_name=user_id)
        return queryset
    
class UserRatingListView(generics.ListAPIView):
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Rating.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user=user_id)
        return queryset
    
class UserComentListView(generics.ListAPIView):
    serializer_class = ComentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Coment.objects.all()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user=user_id)
        return queryset