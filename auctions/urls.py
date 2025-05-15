from django.urls import path, include
from .views import (
    AuctionListCreateView,
    AuctionDetailView,
    CategoryListView,
    CategoryDetailView,
    BidListCreateView,
    BidDetailView,
    RatingListCreateView,
    RatingDetailView,
    ComentDetailView,
    ComentListCreateView,
    UserAuctionListView,
    UserBidListView,
    UserRatingListView,
    UserComentListView,
)

app_name = 'auctions'
urlpatterns = [
    path('', AuctionListCreateView.as_view(), name='auction-list-create'),
    path('<int:pk>/', AuctionDetailView.as_view(), name='auction-detail'),

    # Categories
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('category/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),

    # Bids
    path('<int:auction_id>/bids/', BidListCreateView.as_view(), name='bid-list'),
    path('<int:auction_id>/bids/<int:pk>/', BidDetailView.as_view(), name='bid-detail'),
    
    # Ratings
    path('<int:auction_id>/ratings/', RatingListCreateView.as_view(), name='rating-list'),
    path('<int:auction_id>/ratings/<int:pk>/', RatingDetailView.as_view(), name='rating-detail'),

    # Comments
    path('<int:auction_id>/comments/', ComentListCreateView.as_view(), name='comment-list'),
    path('<int:auction_id>/comments/<int:pk>/', ComentDetailView.as_view(), name='comment-detail'),
    
    # User
    path('user/auctions/', UserAuctionListView.as_view(), name='user-auctions'),
    path('user/bids/', UserBidListView.as_view(), name='user-bids'),
    path('user/ratings/', UserRatingListView.as_view(), name='user-ratings'),
    path('user/coments/', UserComentListView.as_view(), name='user-coments'),
]
