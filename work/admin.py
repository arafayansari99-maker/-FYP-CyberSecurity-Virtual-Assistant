from django.contrib import admin
from work.models import login, signup, Bugs, EncryptedFile


@admin.register(login)
class LoginAdmin(admin.ModelAdmin):
    list_display = ("email", "date")
    search_fields = ("email",)
    list_filter = ("date",)


@admin.register(signup)
class SignupAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "date")
    search_fields = ("name", "email")
    list_filter = ("date",)


@admin.register(Bugs)
class BugsAdmin(admin.ModelAdmin):
    list_display = ("company_name", "website_url", "email", "pricing")
    search_fields = ("company_name", "email")
    list_filter = ("pricing",)


@admin.register(EncryptedFile)
class EncryptedFileAdmin(admin.ModelAdmin):
    list_display = ("filename", "uploaded_at", "encrypted_key")
    search_fields = ("filename",)
    list_filter = ("uploaded_at",)
    readonly_fields = ("uploaded_at",)