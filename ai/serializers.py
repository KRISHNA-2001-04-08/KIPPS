from rest_framework import serializers
from .models import Conversation, Message, ConversationAnalysis

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("id", "sender", "text", "created_at")


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ("id", "title", "created_at", "messages")


class ConversationUploadSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True)
    messages = serializers.ListField()

    def validate_messages(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("messages must be a non-empty list")
        for m in value:
            if not isinstance(m, dict) or "sender" not in m or "message" not in m:
                raise serializers.ValidationError("each message must be dict with 'sender' and 'message'")
        return value


class ConversationAnalysisSerializer(serializers.ModelSerializer):
    conversation = ConversationSerializer(read_only=True)

    class Meta:
        model = ConversationAnalysis
        fields = "__all__"
