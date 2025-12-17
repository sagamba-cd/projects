from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Profile, CustomUser

# Profile admin
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_role', 'location', 'poultry_size', 'telephone')
    list_filter = ('location',)  # ✅ only real fields here

    def get_role(self, obj):
        return obj.user.role
    get_role.short_description = 'Role'
    get_role.admin_order_field = 'user__role'


# CustomUser admin
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_superuser')
    list_filter = ('role', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email')

    # Add custom actions
    actions = ['reset_password']

    def reset_password(self, request, queryset):
        for user in queryset:
            user.set_password('default123')  # reset to default
            user.save()
        self.message_user(request, "Selected users' passwords have been reset.")
