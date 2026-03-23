from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)

    def __str__(self):
        return self.name
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    place = models.ForeignKey('Place', on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username} - {self.place.name}"
    
class State(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='states/', blank=True, null=True)  # ✅ ADD

    def __str__(self):
        return self.name


class Season(models.Model):
    name = models.CharField(max_length=50)
    image = models.ImageField(upload_to='seasons/', blank=True, null=True)  # ✅ ADD

    def __str__(self):
        return self.name
class Place(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField()
    best_season = models.CharField(max_length=100)
    map_link = models.URLField()
    image_url = models.URLField(blank=True, null=True)
    address = models.CharField(max_length=255)
    favorites = models.ManyToManyField(User, related_name='favorite_places', blank=True)
    # 🔥 ADD THESE TWO LINES
    state = models.ForeignKey(State, on_delete=models.CASCADE, null=True, blank=True)
    season = models.ManyToManyField(Season, blank=True)

    def __str__(self):
        return self.name




class PlaceRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='place_requests'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='place_requests'
    )

    name = models.CharField(max_length=200)
    description = models.TextField()
    best_season = models.CharField(max_length=100)
    map_link = models.URLField()
    image = models.ImageField(upload_to='places/', blank=True, null=True)
    address = models.CharField(max_length=255)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.status}"


class Package(models.Model):
    """Approved tour packages"""
    business_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='packages'
    )
    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name='packages'
    )
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.IntegerField()
    includes = models.TextField(help_text="What's included in the package")
    image_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    # Contact Details
    contact_name = models.CharField(max_length=100, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_website = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.place.name}"


class PackageRequest(models.Model):
    """Package requests submitted by business team for admin approval"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    business_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='package_requests'
    )
    place = models.ForeignKey(
        Place,
        on_delete=models.CASCADE,
        related_name='package_requests'
    )
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.IntegerField()
    includes = models.TextField()
    image_url = models.URLField(blank=True, null=True)
    
    # Contact Details
    contact_name = models.CharField(max_length=100, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_website = models.URLField(blank=True, null=True)
    
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.status}"
