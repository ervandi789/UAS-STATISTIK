"""Skenario beban: tiap user mengirim request berturut-turut tanpa jeda."""
from locust import constant, task
from locust.contrib.fasthttp import FastHttpUser

from config import ENDPOINT


class ApiUser(FastHttpUser):
    wait_time = constant(0)

    @task
    def get_data(self):
        self.client.get(ENDPOINT)
