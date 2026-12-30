"""locust -f loadtest/locustfile.py --host http://localhost:8000 -u 50 -r 10 -t 2m --headless --csv results/locust"""
import random

from locust import HttpUser, between, task

QUESTIONS = ["Why is Project Alpha over budget in Q3?", "Summarise Project Alpha Q3 budget variance",
             "Which invoices pushed Alpha over budget in Q3?", "What drives Alpha's Q3 overspend?"]


class FinanceAnalyst(HttpUser):
    wait_time = between(0.5, 2)

    @task
    def ask(self):
        q = random.choice(QUESTIONS) + f" #{random.randint(1, 50)}"
        self.client.post("/ask", json={"question": q}, name="/ask")
