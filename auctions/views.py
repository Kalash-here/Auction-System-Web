import json
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import User, Category, Listing, Bid, Comment
from .forms import ListingForm

def index(request):
    active_listings = Listing.objects.filter(is_active=True).order_by("-created_at")
    return render(request, "auctions/index.html", {
        "listings": active_listings
    })

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")

def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")

@login_required
def create_listing(request):
    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.creator = request.user
            listing.save()
            return redirect("listing", id=listing.id)
    else:
        form = ListingForm()
    return render(request, "auctions/create.html", {
        "form": form
    })

def listing_detail(request, id):
    listing = get_object_or_404(Listing, pk=id)
    bids = listing.bids.all()
    comments = listing.comments.all()
    is_watcher = request.user.is_authenticated and listing.watchers.filter(id=request.user.id).exists()
    return render(request, "auctions/listing.html", {
        "listing": listing,
        "bids": bids,
        "comments": comments,
        "is_watcher": is_watcher
    })

@login_required
def place_bid(request, id):
    listing = get_object_or_404(Listing, pk=id)
    if request.method == "POST":
        try:
            amount = float(request.POST["amount"])
            if amount > listing.current_price and listing.is_active:
                Bid.objects.create(listing=listing, user=request.user, amount=amount)
                listing.current_price = amount
                listing.save()
        except (ValueError, KeyError):
            pass
    return redirect("listing", id=id)

@login_required
def close_auction(request, id):
    listing = get_object_or_404(Listing, pk=id)
    if listing.creator == request.user and listing.is_active:
        listing.is_active = False
        listing.save()
    return redirect("listing", id=id)

@login_required
def add_comment(request, id):
    listing = get_object_or_404(Listing, pk=id)
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if content:
            Comment.objects.create(listing=listing, user=request.user, content=content)
    return redirect("listing", id=id)

@login_required
def toggle_watchlist(request, id):
    listing = get_object_or_404(Listing, pk=id)
    if request.method == "POST":
        if listing.watchers.filter(id=request.user.id).exists():
            listing.watchers.remove(request.user)
        else:
            listing.watchers.add(request.user)
    return redirect("listing", id=id)

@login_required
def watchlist(request):
    listings = request.user.watchlist.all()
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })

def categories(request):
    return render(request, "auctions/categories.html", {
        "categories": Category.objects.all()
    })

def category_list(request, name):
    category = get_object_or_404(Category, name=name)
    return render(request, "auctions/index.html", {
        "listings": category.listings.filter(is_active=True),
        "category": category
    })

def get_bid_api(request, id):
    listing = get_object_or_404(Listing, pk=id)
    return JsonResponse({"current_price": listing.current_price, "is_active": listing.is_active})
