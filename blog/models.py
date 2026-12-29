from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


# MODELS CLASSES

class PublishedModel(models.Manager):
  def get_queryset(self):
    return super().get_queryset().filter(status=Post.Status.PUBLISHED)


class Post(models.Model) :
  objects = models.Manager()
  published = PublishedModel()

  class Status(models.TextChoices):
    DRAFT = 'DF','Draft'
    PUBLISHED = 'PB','Published'

  title = models.CharField(max_length=250)
  slug = models.SlugField(
    max_length=250,
    unique_for_date='publish',
  )
  author = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='blog_posts',
    default=1,
  )

  body = models.TextField()
  publish = models.DateTimeField(default = timezone.now)
  created = models.DateTimeField(auto_now_add= True)
  updated = models.DateTimeField(auto_now =True)
  status = models.CharField(
    max_length=2,
    choices=Status,
    default=Status.DRAFT,
  )


  class Meta:
    ordering = ['-publish']
    indexes  = [
      models.Index(fields=['-publish']),
    ]
  
  def __str__(self):
    return self.title

  def get_absolute_url(self):
    return reverse(
      'blog:post_detail',
      args=[
        self.publish.year,
        self.publish.month,
        self.publish.day,
        self.slug
      ],
    )
"""
#FAV POST RIENG LOC RIENG
class FavouritePost(models.Model):
  pk = models.CompositePrimaryKey(
    "user","post"
  )
  user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE
  )
  post = models.ForeignKey(
    'blog.Post',
    on_delete= models.CASCADE
  )
  created = models.DateTimeField(auto_now_add=True)
###
"""