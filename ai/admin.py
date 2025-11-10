from django.contrib import admin
from .models import Conversation, Message, ConversationAnalysis

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "created_at")

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "sender", "text", "created_at")
    list_filter = ("sender",)

@admin.register(ConversationAnalysis)
class ConversationAnalysisAdmin(admin.ModelAdmin):
    list_display = ("conversation", "overall_score", "sentiment", "created_at")
    readonly_fields = ("created_at",)
