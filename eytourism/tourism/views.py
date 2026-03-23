import os
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg

from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
import json
import requests

from django.http import JsonResponse
from .models import Category, Place, PlaceRequest, State, Season, Package, PackageRequest, Favorite
#from contributions.models import Hotel, Review
from .models import Place
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from google import genai
from google.genai import types
from django.shortcuts import redirect, get_object_or_404
from .models import Favorite, Place
from tourism import views
# Initialize Gemini client once at startup
try:
    key = getattr(settings, "GEMINI_API_KEY", None) or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise ValueError("No Gemini API key found in settings.GEMINI_API_KEY or environment")
    gemini_client = genai.Client(api_key=key)
except Exception as e:
    gemini_client = None
    print(f"Error creating GenAI client: {e}")
    print("Please set settings.GEMINI_API_KEY, GEMINI_API_KEY or GOOGLE_API_KEY.")


@csrf_exempt
def chat_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            message = data.get("message", "").strip()

            if not message:
                return JsonResponse({"reply": "Please enter a message."})

            if gemini_client is None:
                return JsonResponse({"reply": "⚠️ GenAI client not initialized. Please configure GEMINI_API_KEY or GOOGLE_API_KEY."})

            model_name = "gemini-3-flash-preview"
            prompt = f"You are a Kerala tourism assistant. Answer clearly.\nUser: {message}"

            try:
                response = gemini_client.models.generate_content(
                    model=model_name,
                    contents=[prompt]
                )

                reply = getattr(response, "text", None)

                if not reply:
                    # Fallback in case response object structure differs
                    reply = response.to_dict().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "⚠️ Received no text from AI")

            except Exception as api_exc:
                print("GenAI API error:", api_exc)
                reply = f"⚠️ Something went wrong: {api_exc}"


        except Exception as e:
            print("EXCEPTION:", e)
            reply = "⚠️ Something went wrong"

        return JsonResponse({"reply": reply})

    return JsonResponse({"reply": "Invalid request"})
from django.http import JsonResponse
from .models import Place

def search_places(request):
    query = request.GET.get('q', '')
    
    results = []
    if query:
        places = Place.objects.filter(name__icontains=query)[:5]

        for place in places:
            results.append({
                'id': place.id,
                'name': place.name
            })

    return JsonResponse(results, safe=False)
def home(request):
    categories = Category.objects.all()[:4]   # show few categories
    places = Place.objects.all()[:6]          # show few places

    return render(request, 'home.html', {
        'categories': categories,
        'places': places
    })
def categories(request):
    categories = Category.objects.all()
    states = State.objects.all()
    seasons = Season.objects.all()

    image_map = {
        "Beach": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e",
        "Mountains": "https://images.unsplash.com/photo-1501785888041-af3ef285b470",
        "Forest": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",
        "Heritage": "https://images.unsplash.com/photo-1583394838336-acd977736f90",
    }

    for category in categories:
        category.image = image_map.get(category.name)
    states = State.objects.all()
    seasons = Season.objects.all()

    return render(request, 'categories.html', {
        'categories': categories,
        'states': states,
        'seasons': seasons
    })

def all_places(request):
    places = Place.objects.all()

    state = request.GET.get('state')
    season = request.GET.get('season')
    query = request.GET.get('q')
    

    if state:
        places = places.filter(state_id=state)

    if season:
        places = places.filter(season__id=season)
    if query:
        places = places.filter(name__icontains=query)

    states = State.objects.all()
    seasons = Season.objects.all()

    return render(request, 'places.html', {
        'places': places,
        'category': None,
        'states': states,
        'seasons': seasons
    })

def places(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    places = Place.objects.filter(category=category).select_related(
        'state', 'category'
    ).prefetch_related('season').annotate(
        avg_rating=Avg('reviews__rating')
    )

    state = request.GET.get('state')
    season = request.GET.get('season')

    if state:
        places = places.filter(state__id=state)

    if season:
        places = places.filter(season__id=season)

    states = State.objects.all()
    seasons = Season.objects.all()

    return render(request, 'places.html', {
        'category': category,
        'places': places,
        'states': states,
        'seasons': seasons
    })

import re
from urllib.parse import urlparse


def _get_map_embed_url(map_link):
    if not map_link:
        return ''

    if 'google.com/maps' in map_link or 'google.co.in/maps' in map_link:
        if '/maps/embed' in map_link:
            return map_link

        # Convert standard Google Maps formats to embedable path
        if '/maps/' in map_link:
            return map_link.replace('/maps/', '/maps/embed/', 1)

    if 'openstreetmap.org' in map_link:
        if '/export/embed.html' in map_link:
            return map_link
        # Some URL forms have query center coords in ?mlat,mlon
        return map_link

    # For generic URLs, we'll try to use coordinates fallback from the place coords.
    return ''


def _parse_lat_lng_from_link(map_link):
    """Extract coords from a Google Maps URL if present."""
    if not map_link:
        return None, None

    # format: @12.34,56.78,17z
    m = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', map_link)
    if m:
        return float(m.group(1)), float(m.group(2))

    # format: !3d12.34!4d56.78
    m2 = re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)', map_link)
    if m2:
        return float(m2.group(1)), float(m2.group(2))

    return None, None


def place_details(request, place_id):
    place = get_object_or_404(Place, id=place_id)

    map_embed_url = _get_map_embed_url(place.map_link)
    dest_lat, dest_lng = _parse_lat_lng_from_link(place.map_link)

    if dest_lat is None or dest_lng is None:
        # fallback to center Kerala, if no coordinates available
        dest_lat, dest_lng = 10.8505, 76.2711

    if not map_embed_url:
        # use OpenStreetMap embed path as fallback
        map_embed_url = f"https://www.openstreetmap.org/export/embed.html?bbox={dest_lng-0.01}%2C{dest_lat-0.01}%2C{dest_lng+0.01}%2C{dest_lat+0.01}&layer=mapnik&marker={dest_lat}%2C{dest_lng}"

    # temporary (to avoid errors)
    hotels = []
    reviews = []

    return render(request, 'place-details.html', {
        'place': place,
        'hotels': hotels,
        'reviews': reviews,
        'map_embed_url': map_embed_url,
        'dest_lat': dest_lat,
        'dest_lng': dest_lng,
    })
# ==========================
# USER – REQUEST A PLACE
# ==========================
@login_required
def request_place(request):
    categories = Category.objects.all()

    if request.method == 'POST':
        PlaceRequest.objects.create(
            user=request.user,
            category_id=request.POST['category'],
            name=request.POST['name'],
            description=request.POST['description'],
            best_season=request.POST['best_season'],
            map_link=request.POST['map_link'],
            image=request.FILES.get('image'),
            address=request.POST['address'],
        )
        return redirect('categories')

    return render(request, 'request-place.html', {
        'categories': categories
    })
def add_to_favorites(request, place_id):
    place = get_object_or_404(Place, id=place_id)

    # avoid duplicate
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        place=place
    )

    return redirect('place_detail', place_id=place.id)

@login_required
def remove_from_favorites(request, place_id):
    place = get_object_or_404(Place, id=place_id)
    
    # Remove the favorite if it exists
    Favorite.objects.filter(
        user=request.user,
        place=place
    ).delete()
    
    return redirect('my_favorites')

@login_required
def check_favorite(request, place_id):
    """Check if a place is favorited by the current user"""
    place = get_object_or_404(Place, id=place_id)
    is_favorite = Favorite.objects.filter(
        user=request.user,
        place=place
    ).exists()
    
    return JsonResponse({'is_favorite': is_favorite})

@login_required
def toggle_favorite(request, place_id):
    """Toggle favorite status for a place"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    place = get_object_or_404(Place, id=place_id)
    
    # Check if already favorited
    favorite = Favorite.objects.filter(
        user=request.user,
        place=place
    ).first()
    
    if favorite:
        # Remove from favorites
        favorite.delete()
        status = 'removed'
    else:
        # Add to favorites
        Favorite.objects.create(
            user=request.user,
            place=place
        )
        status = 'added'
    
    return JsonResponse({'status': status})

def my_favorites(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('place').annotate(
        avg_rating=Avg('place__reviews__rating')
    )
    return render(request, 'my-favorites.html', {
        'favorites': favorites
    })

# ==========================
# ADMIN – APPROVE / REJECT
# ==========================
@staff_member_required
def place_requests(request):
    requests = PlaceRequest.objects.filter(status='pending')
    return render(request, 'admin-place-requests.html', {
        'requests': requests
    })


@staff_member_required
def approve_place(request, request_id):
    req = get_object_or_404(PlaceRequest, id=request_id)

    place = Place.objects.create(
    category=req.category,
    name=req.name,
    description=req.description,
    best_season=req.best_season,
    map_link=req.map_link,
    image_url=req.image_url,
    address=req.address,
    state=None  # or assign default state later
)

    req.status = 'approved'
    req.save()

    return redirect('place_requests')


@staff_member_required
def reject_place(request, request_id):
    req = get_object_or_404(PlaceRequest, id=request_id)
    req.status = 'rejected'
    req.save()

    return redirect('place_requests')
# ==========================
# AI TOURISM CHATBOT
# ==========================

def chatbot_page(request):
    return render(request, "chatbot.html")

# ==========================
# BUSINESS TEAM - PACKAGE MANAGEMENT
# ==========================

@login_required
def business_team_dashboard(request):
    """Business team dashboard - shows their package requests and approved packages"""
    user = request.user

    # Ensure any approved requests have an approved Package record.
    approved_requests = PackageRequest.objects.filter(business_user=user, status='approved')
    for req in approved_requests:
        Package.objects.get_or_create(
            business_user=req.business_user,
            place=req.place,
            name=req.name,
            defaults={
                'description': req.description,
                'price': req.price,
                'duration_days': req.duration_days,
                'includes': req.includes,
                'image_url': req.image_url,
                'contact_name': req.contact_name,
                'contact_phone': req.contact_phone,
                'contact_email': req.contact_email,
                'contact_website': req.contact_website,
                'is_active': True,
            }
        )

    # Get package requests (pending, approved, rejected)
    package_requests = PackageRequest.objects.filter(business_user=user)

    # Get approved packages
    approved_packages = Package.objects.filter(business_user=user, is_active=True)

    return render(request, 'business-dashboard.html', {
        'package_requests': package_requests,
        'approved_packages': approved_packages,
    })

@login_required
def add_package(request):
    """Business team adds a new package - will be submitted for approval"""
    if request.method == 'POST':
        place_id = request.POST.get('place')
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        duration_days = request.POST.get('duration_days')
        includes = request.POST.get('includes')
        image_url = request.POST.get('image_url')
        contact_name = request.POST.get('contact_name')
        contact_phone = request.POST.get('contact_phone')
        contact_email = request.POST.get('contact_email')
        contact_website = request.POST.get('contact_website')
        
        place = get_object_or_404(Place, id=place_id)
        
        # Create package request
        package_request = PackageRequest.objects.create(
            business_user=request.user,
            place=place,
            name=name,
            description=description,
            price=price,
            duration_days=duration_days,
            includes=includes,
            image_url=image_url,
            contact_name=contact_name,
            contact_phone=contact_phone,
            contact_email=contact_email,
            contact_website=contact_website
        )
        
        return redirect('business_dashboard')
    
    places = Place.objects.all()
    return render(request, 'add-package.html', {'places': places})

# ==========================
# ADMIN - PACKAGE APPROVAL
# ==========================

@staff_member_required
def package_requests(request):
    """Admin view - see all pending package requests"""
    requests = PackageRequest.objects.filter(status='pending')
    return render(request, 'admin-package-requests.html', {
        'requests': requests
    })

@staff_member_required
def approve_package(request, request_id):
    """Admin approves a package"""
    package_req = get_object_or_404(PackageRequest, id=request_id)
    
    # Create approved package
    Package.objects.create(
        business_user=package_req.business_user,
        place=package_req.place,
        name=package_req.name,
        description=package_req.description,
        price=package_req.price,
        duration_days=package_req.duration_days,
        includes=package_req.includes,
        image_url=package_req.image_url,
        contact_name=package_req.contact_name,
        contact_phone=package_req.contact_phone,
        contact_email=package_req.contact_email,
        contact_website=package_req.contact_website,
        is_active=True
    )
    
    # Update request status
    package_req.status = 'approved'
    package_req.save()
    
    return redirect('package_requests')

@staff_member_required
def reject_package(request, request_id):
    """Admin rejects a package"""
    package_req = get_object_or_404(PackageRequest, id=request_id)
    package_req.status = 'rejected'
    package_req.save()
    
    return redirect('package_requests')

@login_required
def view_packages(request):
    """Regular users view approved packages"""
    packages = Package.objects.filter(is_active=True).select_related('place', 'business_user')
    
    # Optional filter by place
    place_id = request.GET.get('place')
    if place_id:
        packages = packages.filter(place__id=place_id)
    
    places = Place.objects.all()
    
    return render(request, 'view-packages.html', {
        'packages': packages,
        'places': places
    })

