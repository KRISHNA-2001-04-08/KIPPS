from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

class SmokeTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_upload_and_analyse(self):
        payload = {
            "title": "Test conv",
            "messages": [
                {"sender": "user", "message": "Hi I have an issue with my order."},
                {"sender": "ai", "message": "Sorry to hear that. Can you share your order id?"},
                {"sender": "user", "message": "It's 123"},
                {"sender": "ai", "message": "Thanks! Your order has been shipped."}
            ]
        }
        r = self.client.post(reverse('conversations'), payload, format='json')
        self.assertEqual(r.status_code, 201)
        conv_id = r.data["id"]
        r2 = self.client.post(reverse('analyse'), {"conversation_id": conv_id}, format='json')
        self.assertEqual(r2.status_code, 200)
        r3 = self.client.get(reverse('reports'))
        self.assertEqual(r3.status_code, 200)
