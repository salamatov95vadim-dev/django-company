from django.shortcuts import render

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import News, Comment
from .forms import RegisterForm, CommentForm, NewsForm

def home(request):
    latest_news = News.objects.order_by('-publication_date')[:3]
    return render(request, 'news/home.html', {'latest_news': latest_news})

def contacts(request):
    return render(request, 'news/contacts.html')

def news_list(request):
    query = request.GET.get('q')
    sort = request.GET.get('sort')

    news = News.objects.all()

    if query:
        news = news.filter(title__icontains=query)

    if sort == 'old':
        news = news.order_by('publication_date')
    else:
        news = news.order_by('-publication_date')

    return render(request, 'news/news_list.html', {'news': news})

def news_detail(request, pk):
    news_item = get_object_or_404(News, pk=pk)
    comments = news_item.comments.filter(is_active=True)

    if request.method == 'POST':
        form = CommentForm(request.POST)

        if form.is_valid() and request.user.is_authenticated:
            comment = form.save(commit=False)
            comment.news = news_item
            comment.user = request.user
            comment.save()
            return redirect('news_detail', pk=news_item.pk)
    else:
        form = CommentForm()

    return render(request, 'news/news_detail.html', {
        'news_item': news_item,
        'comments': comments,
        'form': form
    })

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'news/register.html', {'form': form})

def is_staff_user(user):
    return user.is_staff or user.is_superuser

@user_passes_test(is_staff_user)
def news_create(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)

        if form.is_valid():
            news = form.save(commit=False)
            news.author = request.user
            news.save()
            return redirect('news_list')
    else:
        form = NewsForm()

    return render(request, 'news/news_create.html', {'form': form})
