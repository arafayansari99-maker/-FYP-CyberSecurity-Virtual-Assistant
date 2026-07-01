from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, FileResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils.html import escape
from django.db import connection
from django.conf import settings
import os
import random
import base64
import cv2
import numpy as np
import openai
import datetime

from .models import signup, Bugs, EncryptedFile
from .forms import FileUploadForm


def index(request):
    """Signup page - user registration."""
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if signup.objects.filter(email=email).exists():
            messages.error(request, 'Email is already registered. Try login')
            return render(request, 'signup.html')

        signupinfo = signup(name=name, email=email, date=datetime.datetime.now())
        signupinfo.set_password(password)  # Hash the password properly
        signupinfo.save()

        messages.success(request, 'You have successfully signed up! Please log in.')
        return redirect('login')
    return render(request, 'signup.html')


def user_login(request):
    """Login page - user authentication."""
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = signup.objects.get(email=email)
            if user.check_password(password):
                # Login the user using Django's auth system
                user_obj = authenticate(request, username=user.id, password=password)
                if user_obj is None:
                    # Create a Django User for session management
                    from django.contrib.auth.models import User
                    django_user, created = User.objects.get_or_create(
                        username=user.email.split('@')[0],
                        defaults={'email': user.email}
                    )
                    if created:
                        django_user.set_password(password)
                        django_user.save()
                    login(request, django_user)
                else:
                    login(request, user_obj)
                return redirect('home')
            else:
                messages.error(request, 'Invalid password')
        except signup.DoesNotExist:
            messages.error(request, 'Email not found. Please sign up first.')

    return render(request, 'login.html')


def user_logout(request):

    """Logout page - user session termination."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


def home(request):
    """Home page - main dashboard."""
    return render(request, 'homepage.html')



def document(request):
    return render(request, 'document.html')


def broken(request):
    return render(request, 'broken.html')


def authentication(request):
    return render(request, 'authentication.html')


def injection(request):
    return render(request, 'injection.html')


def vulner(request):
    return render(request, 'vulner.html')


def insecure(request):
    return render(request, 'insecure.html')


def security(request):
    return render(request, 'security.html')


def bug(request):
    """Bug bounty submission form."""

    if request.method == "POST":
        company_name = request.POST.get('company_name')
        email = request.POST.get('email')
        website_url = request.POST.get('website_url')
        pricing = request.POST.get('pricing')
        comments = request.POST.get('comments')

        bugs_info = Bugs(
            company_name=company_name,
            email=email,
            website_url=website_url,
            pricing=pricing,
            comments=comments,
        )
        bugs_info.save()
        messages.success(request, 'Bug report submitted successfully!')
    return render(request, 'bug.html')


def pentest(request):
    return render(request, 'pentest.html')


def system(request):
    return render(request, 'system.html')


def awareness(request):
    return render(request, 'awareness.html')


def encrypt_image(image_path):
    """Destroy image pixels to make it unrecognizable using pixel scrambling."""
    img = cv2.imread(image_path)
    if img is None:
        return None, None

    height, width, channels = img.shape
    total_pixels = height * width

    # Scramble pixels
    for _ in range(100000):
        x, y = random.randint(0, width - 1), random.randint(0, height - 1)
        img[y, x] = [random.randint(0, 255) for _ in range(channels)]

    encrypted_path = image_path.replace(".jpg", "_destroyed.jpg")
    cv2.imwrite(encrypted_path, img)

    encryption_key = base64.b64encode(os.urandom(16)).decode()

    return encrypted_path, encryption_key


def encryption_tool(request):
    """Encryption tool - upload and encrypt images."""

    if request.method == "POST" and request.FILES.get("file"):
        uploaded_file = request.FILES["file"]
        filename = uploaded_file.name

        if uploaded_file.content_type.startswith('image/'):
            save_path = os.path.join(settings.MEDIA_ROOT, filename)

            with open(save_path, 'wb') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            encrypted_path, key = encrypt_image(save_path)

            if encrypted_path and key:
                encrypted_file = EncryptedFile.objects.create(
                    file=f"media/{filename}",
                    filename=filename,
                    encrypted_key=key
                )

                return render(request, "encryption_tool.html", {
                    "message": "File uploaded and encrypted successfully!",
                    "file_id": encrypted_file.id,
                    "encrypted_key": key,
                    "download_url": encrypted_path
                })
            else:
                return render(request, "encryption_tool.html", {"error": "Error during image encryption."})

        else:
            return render(request, "encryption_tool.html", {"error": "Please upload a valid image file."})

    return render(request, "encryption_tool.html")


def file_upload(request):
    """Alternative file upload view for encryption."""

    if request.method == "POST" and request.FILES.get("file"):
        file = request.FILES["file"]
        file_path = default_storage.save(f"uploads/{file.name}", ContentFile(file.read()))
        full_file_path = default_storage.path(file_path)

        encrypted_path, key = encrypt_image(full_file_path)

        if encrypted_path:
            encrypted_file = EncryptedFile.objects.create(
                file=f"media/uploads/{file.name}",
                encrypted_key=key
            )

            return render(request, "encryption_tool.html", {
                "message": "File encrypted successfully!",
                "file_id": encrypted_file.id,
                "encrypted_file_path": encrypted_path
            })
        else:
            return render(request, "encryption_tool.html", {"error": "Encryption failed. Invalid image file."})

    return render(request, "encryption_tool.html")


def decrypt_tool(request):
    """Decryption tool - decrypt files using key."""

    from cryptography.fernet import Fernet

    decrypted_file_url = None
    error_message = None

    if request.method == "POST":
        entered_key = request.POST.get("password", "").strip()

        try:
            encrypted_file = EncryptedFile.objects.get(encrypted_key=entered_key)
            if encrypted_file and encrypted_file.file:
                file_path = encrypted_file.file.path
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        encrypted_data = f.read()

                    try:
                        formatted_key = base64.urlsafe_b64encode(entered_key.encode())
                        cipher = Fernet(formatted_key)
                        decrypted_data = cipher.decrypt(encrypted_data)

                        temp_dir = os.path.join(settings.MEDIA_ROOT, 'decrypted')
                        os.makedirs(temp_dir, exist_ok=True)
                        temp_decrypted_path = os.path.join(temp_dir, f"decrypted_{encrypted_file.filename}")

                        with open(temp_decrypted_path, 'wb') as temp_file:
                            temp_file.write(decrypted_data)

                        decrypted_file_url = f"media/decrypted/decrypted_{encrypted_file.filename}"
                    except Exception as e:
                        error_message = f"Decryption failed: Invalid key or corrupted data"
                else:
                    error_message = "Error: File not found on the server!"
            else:
                error_message = "Error: File not found on the server!"
        except EncryptedFile.DoesNotExist:
            error_message = "Error: No file found with this key!"

    return render(request, "encryption_tool.html", {
        "decrypted_file_url": decrypted_file_url,
        "error_message": error_message
    })


def download_file(request, file_id):
    """Download encrypted file."""
    encrypted_file = get_object_or_404(EncryptedFile, id=file_id)
    if os.path.exists(encrypted_file.file.path):
        return FileResponse(open(encrypted_file.file.path, 'rb'), as_attachment=True)
    return HttpResponse("File not found", status=404)


def article(request):
    return render(request, 'article.html')


def podcast(request):
    return render(request, 'podcast.html')


def contact(request):
    return render(request, 'contact.html')


def chatbot(request):
    """AI chatbot for cybersecurity questions using current OpenAI API."""

    if request.method == 'POST':
        user_message = request.POST.get('message')

        if not settings.OPENAI_API_KEY:
            return JsonResponse({'error': 'OpenAI API key not configured'})

        try:
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cybersecurity assistant. Provide helpful, accurate information about cybersecurity topics."},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=150
            )
            chatbot_response = response.choices[0].message.content.strip()
            return JsonResponse({'response': chatbot_response})
        except Exception as e:
            return JsonResponse({'error': str(e)})

    return render(request, 'chatbot.html')


def secure_view(request):

    """Secure database query using parameterized queries to prevent SQL injection."""
    user_input = request.GET.get("input", "")

    # Use parameterized query to prevent SQL injection
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM work_signup WHERE name = %s", [user_input])
        result = cursor.fetchall()

    return JsonResponse({"data": list(result)})