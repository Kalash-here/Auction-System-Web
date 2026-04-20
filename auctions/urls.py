from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    path("create/", views.create_listing, name="create"),
    path("listing/<int:id>/", views.listing_detail, name="listing"),
    path("listing/<int:id>/bid/", views.place_bid, name="bid"),
    path("listing/<int:id>/close/", views.close_auction, name="close"),
    path("listing/<int:id>/comment/", views.add_comment, name="comment"),
    path("listing/<int:id>/watchlist/", views.toggle_watchlist, name="toggle_watchlist"),
    path("watchlist/", views.watchlist, name="watchlist"),
    path("categories/", views.categories, name="categories"),
    path("categories/<str:name>/", views.category_list, name="category_list"),
    path("api/bid/<int:id>/", views.get_bid_api, name="get_bid_api"), # For real-time updates
]
