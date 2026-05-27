

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1dWlkIjoiMDA1MWFjMTgtOWYyNy00NTA0LWFkZDctODkyZTRhZTE3Mzg4IiwidXNlcm5hbWUiOm51bGwsInJvbGUiOiJBUEkiLCJpYXQiOjE3NzgyNjM3ODgsImV4cCI6MTA0MTgxNzczODh9.1It0-pF8iBS2N9PqmMsg0e1RgAfWznTmK85iqsr5j8w"

import asyncio
import httpx


BASE_URL = "https://panel.noproblem-vpn.ru"

COOKIE_NAME = "HBkoEpuZ"
COOKIE_VALUE = "icqlxuEG"


async def main():
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=30.0,
        http2=False,
        trust_env=False,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "remnawave-cookie-test/1.0",
        },
        cookies={
            COOKIE_NAME: COOKIE_VALUE,
        },
    ) as client:
        response = await client.get(
            "/api/users",
            params={
                "size": 25,
                "start": 0,
            },
        )

        print("STATUS:", response.status_code)
        print("CONTENT-TYPE:", response.headers.get("content-type"))

        try:
            print("BODY:", response.json())
        except Exception:
            print("BODY:", response.text[:2000])

        response.raise_for_status()


if __name__ == "__main__":
    asyncio.run(main())