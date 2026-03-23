from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from tourism.models import Place
from .models import Hotel, Review


@login_required
def add_hotel(request, place_id):
    place = get_object_or_404(Place, id=place_id)

    if request.method == 'POST':
        Hotel.objects.create(
            place=place,
            name=request.POST['name'],
            user=request.user
        )
        return redirect('place_details', place_id=place.id)

    return render(request, 'add-hotel.html', {'place': place})


@login_required
def add_review(request, place_id):
    place = get_object_or_404(Place, id=place_id)

    if request.method == 'POST':
        Review.objects.create(
            place=place,
            user=request.user,
            rating=request.POST['rating'],
            comment=request.POST['comment']
        )
        return redirect('place_details', place_id=place.id)

    return render(request, 'add-review.html', {'place': place})
