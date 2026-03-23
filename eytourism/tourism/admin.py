from django.contrib import admin
from .models import Category, Place, PlaceRequest, State, Season, Package, PackageRequest




admin.site.register(State)
admin.site.register(Season)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'best_season')
    list_filter = ('category',)
    search_fields = ('name',)


@admin.register(PlaceRequest)
class PlaceRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'user', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('name', 'user__username')
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        for req in queryset:
            Place.objects.create(
                category=req.category,
                name=req.name,
                description=req.description,
                best_season=req.best_season,
                map_link=req.map_link,
                image_url=req.image_url,
                address=req.address,
            )
            req.status = 'approved'
            req.save()
        self.message_user(request, "Approved successfully")

    approve_requests.short_description = "Approve selected requests"

    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, "Rejected successfully")

    reject_requests.short_description = "Reject selected requests"


@admin.register(PackageRequest)
class PackageRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'business_user', 'place', 'price', 'status', 'created_at')
    list_filter = ('status', 'place')
    search_fields = ('name', 'business_user__username')
    readonly_fields = ('created_at', 'business_user')
    actions = ['approve_packages', 'reject_packages']

    def approve_packages(self, request, queryset):
        for req in queryset:
            Package.objects.create(
                business_user=req.business_user,
                place=req.place,
                name=req.name,
                description=req.description,
                price=req.price,
                duration_days=req.duration_days,
                includes=req.includes,
                image_url=req.image_url,
                contact_name=req.contact_name,
                contact_phone=req.contact_phone,
                contact_email=req.contact_email,
                contact_website=req.contact_website,
                is_active=True
            )
            req.status = 'approved'
            req.save()
        self.message_user(request, "Packages approved successfully")

    approve_packages.short_description = "Approve selected packages"

    def reject_packages(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, "Packages rejected successfully")

    reject_packages.short_description = "Reject selected packages"


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ('name', 'business_user', 'place', 'price', 'is_active')
    list_filter = ('is_active', 'place')
    search_fields = ('name', 'business_user__username')
    readonly_fields = ('business_user',)
