from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger
from django.core.mail import send_mail
from django.http import BadHeaderError
from django.views.decorators.http import require_POST
import logging
import smtplib

from .models import Post
from django.shortcuts import get_object_or_404,render
from django.views.generic import ListView
from .forms import CommentForm, EmailPostFrom

logger = logging.getLogger(__name__)

class PostListView(ListView):
    queryset = Post.published.all()
    context_object_name = 'posts'
    paginate_by = 3
    template_name = 'blog/post/list.html'
"""
#DISPLAY TRANG CHU DE DOOMSCROLL
def post_list(request):
    posts = Post.published.all()
    #Paginator with 3 posts per page
    paginator = Paginator(posts, 3)
    page_number = request.GET.get('page')
    try:
        posts = paginator.get_page(page_number)
    except PageNotAnInteger:
        #ko phai so nguyen thi ve trang dau tien
        posts = paginator.get(1)
    except EmptyPage:
       #neu trang do khong ton tai
       posts = paginator.page(paginator.num_pages)
    return render(
        request,
        'blog/post/list.html',
        {'posts': posts}
    )
"""
#DISPLAY 1 POST DUY NHAT
def post_detail(request,year,month,day,post):
    post = get_object_or_404(
        Post,
        status=Post.Status.PUBLISHED,
        slug = post,
        publish__year = year,
        publish__month = month,
        publish__day = day,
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
        {
            'post': post,
            'comments': post.comments.filter(active=True),
            'comment_form': CommentForm(),
        }
    )
#DISPLAY FORM DE NGUOI DUNG DIEN THONG TIN
def post_share(request,post_id):
    #retreive post by id
    post = get_object_or_404(
        Post,
        id=post_id,
        status=Post.Status.PUBLISHED,
    )

    sent = False
    error = None
    if request.method == 'POST':
        #form submitted
        form = EmailPostFrom(request.POST)
        if form.is_valid():
            #form fields passed validation
            cd = form.cleaned_data
            post_url = request.build_absolute_uri(post.get_absolute_url())
            subject = f"{cd['name']} recommends you read {post.title}"
            message = (
                f"Read \"{post.title}\" at {post_url}\n\n"
                f"{cd['name']} ({cd['email']}) says:\n"
                f"{cd['comments']}"
            )
            try:
                sent = send_mail(
                    subject,
                    message,
                    None,
                    [cd['to']],
                    fail_silently=False,
                ) == 1
                if not sent:
                    error = 'Mail could not be sent. Please try again later.'
            except (BadHeaderError, smtplib.SMTPException, OSError):
                logger.exception('Failed to send post share email')
                error = 'Mail could not be sent. Please try again later.'
    else:
        form = EmailPostFrom()
    return render(
        request,
        'blog/post/share.html',
        {
            'post':post,
            'form':form,
            'sent':sent,
            'error':error,
        }
    )

@require_POST
def post_comment(request, post_id):
    post = get_object_or_404(
        Post,
        id=post_id,
        status=Post.Status.PUBLISHED,
    )
    comment = None
    form = CommentForm(data=request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
    return render(
        request,
        'blog/post/comment.html',
        {
            'post': post,
            'form': form,
            'comment': comment,
        }
    )