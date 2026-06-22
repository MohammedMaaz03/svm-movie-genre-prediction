import os
import pickle
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from io import BytesIO

# SPEED FIX: Load model ONCE at start so login/logout/navigation is instant
SAVED_MODEL_DATA = None
pkl_path = os.path.join(settings.BASE_DIR, 'basics', 'movie_model.pkl')

if os.path.exists(pkl_path):
    with open(pkl_path, 'rb') as f:
        SAVED_MODEL_DATA = pickle.load(f)

def LoginPage(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('pass')
        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user)
            return redirect('predict')
    return render(request, 'login.html')

def SignupPage(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        e = request.POST.get('email')
        p1 = request.POST.get('password1')
        p2 = request.POST.get('password2')
        if p1 == p2:
            User.objects.create_user(u, e, p1).save()
            return redirect('login')
    return render(request, 'signup.html')

def LogoutPage(request):
    logout(request)
    return redirect('login')

@login_required(login_url='login')
def predict(request):
    data = SAVED_MODEL_DATA
    context = {
        'genres': data.get('unique_genres', []),
        'languages': data.get('unique_languages', []),
        'directors': data.get('unique_directors', []),
        'descriptions': data.get('unique_descriptions', []),
    }
    
    if request.method == "POST":
        movie_title = request.POST.get('title', 'Unknown')
        metrics = [float(request.POST.get(m, 0)) for m in ['runtime', 'watches', 'likes', 'fans', 'total_ratings']]
        
        # Scaling and Prediction Logic using pre-loaded RAM data
        scaled = data['scaler'].transform([metrics])
        accuracy = round(max(data['model'].predict_proba(scaled)[0]) * 100, 1)
        filename = f"{movie_title.upper().replace(' ', '_')}.jpg"
        
        context.update({
            'prediction': "BLOCKBUSTER" if accuracy > 75 else "AVERAGE HIT",
            'movie_name': movie_title, 
            'accuracy': accuracy, 
            'poster_pdf': filename,
            'result_color': "#00ffcc" if accuracy > 75 else "#ffcc00",
            'director': request.POST.get('director'), 
            'genre': request.POST.get('genre'), 
            'language': request.POST.get('language'),
            'stars': range(int(accuracy / 20)), 
            'poster_url': f"/static/posters/{filename}",
            'runtime': request.POST.get('runtime'), 
            'watches': request.POST.get('watches'),
            'likes': request.POST.get('likes'), 
            'fans': request.POST.get('fans'),
            'total_ratings': request.POST.get('total_ratings'),
            'description': request.POST.get('description'),
        })
    # render(request, ...) is critical for CSRF token verification
    return render(request, 'movie_rating_prediction.html', context)

@login_required(login_url='login')
def export_pdf(request):
    # PDF Setup matching User Reference Image
    movie = request.GET.get('movie', 'Unknown')
    pred = request.GET.get('pred', 'N/A')
    conf = request.GET.get('conf', '0')
    img_name = request.GET.get('img')
    genre = request.GET.get('genre', 'Unknown')
    lang = request.GET.get('lang', 'Unknown')
    desc = request.GET.get('desc', 'No description available.')
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{movie}_Report.pdf"'
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    mint_green = colors.Color(0, 1, 0.8)

    # 1. Background Poster Image
    img_path = os.path.join(settings.BASE_DIR, 'basics', 'static', 'posters', img_name)
    if os.path.exists(img_path):
        p.drawImage(img_path, 0, 0, width=612, height=792)
    
    # 2. Dark Translucent Overlay (Translucency set to 0.7)
    p.setFillColor(colors.black)
    p.setFillAlpha(0.7) 
    p.rect(0, 0, 612, 792, fill=1)
    p.setFillAlpha(1.0) 
    
    # 3. Headers and Icons
    p.setFont("Helvetica-Bold", 30)
    p.setFillColor(mint_green)
    p.drawCentredString(306, 740, "MOVIE RATING PREDICTOR REPORT")
    
    p.setFont("Helvetica-Bold", 18)
    p.setFillColor(colors.white)
    p.drawString(40, 680, "Inputs Used for Prediction:")
    
    p.setFont("Helvetica", 13)
    y = 650
    inputs = [
        f"Movie Name: {movie.upper()}",
        f"Genre: {genre}",
        f"Language: {lang}",
        f"Runtime: {request.GET.get('runtime')} min",
        f"Watches: {request.GET.get('watches')}",
        f"Likes: {request.GET.get('likes')}",
        f"Fans: {request.GET.get('fans')}",
        f"Total Ratings: {request.GET.get('ratings')}"
    ]
    for line in inputs:
        p.drawString(45, y, f"■ {line}") # Adding square icons per reference
        y -= 25

    # 4. Output Section
    p.setFont("Helvetica-Bold", 18)
    p.setFillColor(mint_green)
    p.drawString(40, y - 20, "Prediction Output:")
    
    p.setFont("Helvetica-Bold", 14)
    p.setFillColor(colors.white)
    p.drawString(45, y - 50, f"■ Predicted Movie Rating: {conf}%")
    p.drawString(45, y - 80, f"■ Rating Category: {pred}")

    # 5. Brief Movie Description (Wrapping applied to prevent overlap)
    p.setFont("Helvetica-Bold", 18)
    p.setFillColor(mint_green)
    p.drawString(40, y - 130, "Brief Movie Description:")
    
    p.setFont("Helvetica-Oblique", 12)
    p.setFillColor(colors.white)
    wrapped_text = simpleSplit(f'"{desc}"', "Helvetica-Oblique", 12, 520)
    y_text = y - 160
    for line in wrapped_text[:8]:
        p.drawString(45, y_text, line)
        y_text -= 18

    p.showPage()
    p.save()
    response.write(buffer.getvalue())
    buffer.close()
    return response