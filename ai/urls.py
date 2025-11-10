from django.urls import path
from .views import ConversationUploadView, AnalyseConversationView, ReportsListView

urlpatterns = [
    path("conversations/", ConversationUploadView.as_view(), name="conversations"),
    path("analyse/", AnalyseConversationView.as_view(), name="analyse"),
    path("reports/", ReportsListView.as_view(), name="reports"),
]
