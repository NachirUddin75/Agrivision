from django.urls import path

from .views import (
    SupportRequestListCreateView,
    SupportReplyCreateView,
    ContactUsView,
)


urlpatterns = [
    path(
        "",
        SupportRequestListCreateView.as_view(),
        name="support-list-create",
    ),
    path(
        "<int:support_id>/reply/",
        SupportReplyCreateView.as_view(),
        name="support-reply-create",
    ),
    path(
        "contact/",
        ContactUsView.as_view(),
        name="support-contact",
    ),
]
