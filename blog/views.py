from django.shortcuts import render
from .models import Post
from django.http import Http404
from django.shortcuts import get_object_or_404
def post_list(request):
    posts = Post.published.all()
    return render(
        request,
        'blog/post/list.html',
        {'posts': posts}
    )
#DISPLAY 1 POST DUY NHAT
def post_detail(request,id):
    post = get_object_or_404(
        Post,
        id=id,
        status=Post.Status.PUBLISHED,
    )
    """
    try:
        post = Post.published.get(id=id)
    except Post.DoesNotExist:
        raise Http404("No Post Found.")
    """
    return render(
        request,
        'blog/post/detail.html',
        {'post' : post}
    )