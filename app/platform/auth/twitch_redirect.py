def twitch_oauth_redirect_url(port: int) -> str:
    return f"http://localhost:{port}/api/v1/bot/callback"
