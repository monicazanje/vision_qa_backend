"""Local end-to-end smoke test: register -> login -> /qa/ask -> /history.
Uses the stub VLM (no GEMINI_API_KEY) and SQLite. Redis may be absent — cache
and rate-limit fail open, which is expected."""
import io

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


def main() -> None:
    with TestClient(app) as c:
        # Auth requirement enforced.
        assert c.get("/history").status_code == 401

        r = c.post("/auth/register", json={"email": "a@b.com", "password": "secret"})
        assert r.status_code in (201, 409), r.text

        r = c.post("/auth/login", json={"email": "a@b.com", "password": "secret"})
        assert r.status_code == 200, r.text
        token = r.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}

        # Build a tiny JPEG frame.
        buf = io.BytesIO()
        Image.new("RGB", (64, 64), (120, 120, 120)).save(buf, "JPEG")
        files = {"image": ("frame.jpg", buf.getvalue(), "image/jpeg")}
        data = {"question": "What is this?", "context": "car,person"}

        r = c.post("/qa/ask", headers=h, files=files, data=data)
        assert r.status_code == 200, r.text
        body = r.json()
        assert {"answer", "latency_ms", "provider", "cached"} <= body.keys(), body
        print("ASK      ->", body)

        r = c.get("/history", headers=h)
        assert r.status_code == 200, r.text
        print("HISTORY  ->", len(r.json()), "entries")

        print("HEALTH   ->", c.get("/health").json())

        # Bad login rejected.
        assert c.post("/auth/login", json={"email": "a@b.com", "password": "x"}).status_code == 401

    print("\nSMOKE OK")


if __name__ == "__main__":
    main()
