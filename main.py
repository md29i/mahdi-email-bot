
import requests
import random
import string
import re
import time

API = "https://api.mail.tm"

def create_email():
    domains = requests.get(f"{API}/domains").json()
    domain = domains["hydra:member"][0]["domain"]

    username = "mahdi" + ''.join(
        random.choices(string.ascii_lowercase + string.digits, k=8)
    )
    email = f"{username}@{domain}"
    password = ''.join(
        random.choices(string.ascii_letters + string.digits, k=16)
    )

    requests.post(
        f"{API}/accounts",
        json={"address": email, "password": password}
    ).raise_for_status()

    token = requests.post(
        f"{API}/token",
        json={"address": email, "password": password}
    ).json()["token"]

    print("\nYour temporary email:", email)
    return email, token

def check_messages(token):
    headers = {"Authorization": f"Bearer {token}"}
    seen = set()

    print("\nWaiting for incoming messages...")

    while True:
        try:
            response = requests.get(
                f"{API}/messages",
                headers=headers
            )
            response.raise_for_status()

            messages = response.json()["hydra:member"]

            for msg in messages:
                if msg["id"] in seen:
                    continue

                seen.add(msg["id"])

                details = requests.get(
                    f'{API}/messages/{msg["id"]}',
                    headers=headers
                ).json()

                content = details.get("text", "")
                codes = re.findall(
                    r'(?<!\d)\d{4,8}(?!\d)',
                    content
                )

                print("\nNew message!")
                print("From:", msg["from"]["address"])
                print("Subject:", msg["subject"])
                print("Verification codes:", codes or "Not found")
                print("Message:", content)

        except Exception as error:
            print("Error:", error)

        time.sleep(10)

if __name__ == "__main__":
    email, token = create_email()
    check_messages(token)
