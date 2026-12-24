"""Run Campus Canteen locally and expose it to the internet with ngrok.

Setup (one time):
    pip install pyngrok
    ngrok config add-authtoken <YOUR_NGROK_AUTHTOKEN>

Usage:
    python run_with_ngrok.py
"""

import os
import sys

try:
    from pyngrok import ngrok
except ImportError:
    print("Error: 'pyngrok' is not installed.")
    print("Install it with: pip install pyngrok")
    sys.exit(1)

from app import app


def main():
    port = int(os.environ.get("PORT", 5000))

    # Optional: read authtoken from environment variable if provided
    authtoken = os.environ.get("NGROK_AUTHTOKEN")
    if authtoken:
        ngrok.set_auth_token(authtoken)

    # Open a public HTTPS tunnel to our local Flask port
    tunnel = ngrok.connect(addr=port, proto="http", bind_tls=True)
    public_url = tunnel.public_url

    print("\n" + "=" * 60)
    print("  Campus Canteen is LIVE on the internet!")
    print("=" * 60)
    print(f"  Menu (Share with students): {public_url}/")
    print(f"  Cart Page:                  {public_url}/cart")
    print(f"  Track Orders:               {public_url}/orders")
    print(f"  Admin Dashboard:            {public_url}/admin")
    print(f"  Local URL:                  http://127.0.0.1:{port}/")
    print("=" * 60)
    print("  Press CTRL+C to stop the server and close the tunnel.\n")

    try:
        # IMPORTANT: Keep debug=False and use_reloader=False for public demos!
        # - debug=False prevents exposing Flask's interactive debugger.
        # - use_reloader=False prevents opening duplicate ngrok tunnels.
        app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)
    finally:
        ngrok.disconnect(public_url)
        ngrok.kill()


if __name__ == "__main__":
    main()
