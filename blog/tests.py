

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.urls import reverse
from unittest import skipUnless

from .models import Post


class PostSearchTests(TestCase):
    def setUp(self):
        self.author = get_user_model().objects.create_user(username='search-user')

    @skipUnless(connection.vendor == 'postgresql', 'PostgreSQL full-text search required')
    def test_search_returns_ranked_published_posts_only(self):
        published_post = Post.objects.create(
            title='Published post',
            slug='published-post-search',
            author=self.author,
            body='A post about framework search.',
            status=Post.Status.PUBLISHED,
        )
        more_relevant_post = Post.objects.create(
            title='More relevant post',
            slug='more-relevant-post-search',
            author=self.author,
            body='framework framework framework',
            status=Post.Status.PUBLISHED,
        )
        title_match_post = Post.objects.create(
            title='Framework match in title',
            slug='framework-match-in-title',
            author=self.author,
            body='This body does not contain the query.',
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
        results = list(response.context['results'])
        self.assertEqual(
            {post.pk for post in results},
            {more_relevant_post.pk, title_match_post.pk},
        )
        ranks = [post.rank for post in results]
        self.assertEqual(ranks, sorted(ranks, reverse=True))
        self.assertNotIn(published_post.pk, {post.pk for post in results})
        self.assertGreaterEqual(ranks[-1], 0.3)
        self.assertContains(response, 'More relevant post')
        self.assertContains(response, 'Framework match in title')
        self.assertNotContains(response, 'Draft post')

    def test_blank_search_returns_no_results(self):
        response = self.client.get(reverse('blog:post_search'), {'query': '  '})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['results']), [])
        self.assertContains(response, 'Enter a search term')

    @skipUnless(connection.vendor == 'postgresql', 'PostgreSQL full-text search required')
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
