

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Post


class PostSearchTests(TestCase):
    def setUp(self):
        self.author = get_user_model().objects.create_user(username='search-user')

    def test_search_returns_matching_published_posts_only(self):
        published_post = Post.objects.create(
            title='Published post',
            slug='published-post-search',
            author=self.author,
            body='A post about framework search.',
            status=Post.Status.PUBLISHED,
        )
        Post.objects.create(
            title='Draft post',
            slug='draft-post-search',
            author=self.author,
            body='A draft about framework search.',
            status=Post.Status.DRAFT,
        )

        response = self.client.get(
            reverse('blog:post_search'),
            {'query': 'framework'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['results']), [published_post])
        self.assertContains(response, 'Published post')
        self.assertNotContains(response, 'Draft post')

    def test_blank_search_returns_no_results(self):
        response = self.client.get(reverse('blog:post_search'), {'query': '  '})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['results']), [])
        self.assertContains(response, 'Enter a search term')

    def test_search_matches_title(self):
        matching_post = Post.objects.create(
            title='A distinctive searchable title',
            slug='distinctive-searchable-title',
            author=self.author,
            body='The body does not contain the query.',
            status=Post.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse('blog:post_search'),
            {'query': 'distinctive searchable'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['results']), [matching_post])
