from django import forms
from .models import Comment


class SearchForm(forms.Form):
    query = forms.CharField(max_length=250, label='Search posts')


class EmailPostFrom(forms.Form):
    name = forms.CharField(max_length=250)
    email = forms.EmailField()
    to = forms.EmailField()
    comments = forms.CharField(
        required=False,
        widget = forms.Textarea,
    )

class CommentBoundField(forms.BoundField):
    comment_class = "comment"
    def css_classes(self, extra_classes = None):
        result = super().css_classes(extra_classes)
        if self.comment_class not in result:
            result += f" {self.comment_class}"
        return result.strip()

class CommentForm(forms.ModelForm):
    bound_field_class = CommentBoundField
    class Meta:
        model = Comment
        fields = ['name','email','body']
