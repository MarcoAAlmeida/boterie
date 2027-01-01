"""Starts the youtube MCP server (pauling-ai/youtube-mcp-server) with its credentials from .env, not from files in ~/.youtube-mcp.

Claude Code starts it, with the Python of the uv tool, which has the server's packages:
  claude mcp add youtube -s user -- <uv tool dir>/youtube-studio-mcp/Scripts/python.exe <this file>
.env: YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET, of the Google app, and YOUTUBE_REFRESH_TOKEN, which youtube_auth writes
when Marco signs in. The short-lived access token stays in memory. Never print any of them: stdout is the server's.
"""
import sys

import env

sys.path.pop(0)  # so that no script here is taken for one of the server's packages

from google.oauth2.credentials import Credentials  # noqa: E402
from google_auth_oauthlib.flow import InstalledAppFlow  # noqa: E402
from youtube_mcp import auth  # noqa: E402

GOOGLE = {"auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token"}


class InEnv:
    """Stands where the server expects a file's path."""

    def __init__(self, *names):
        self.names = names

    def exists(self):
        return all(env.get(n) for n in self.names)

    def __str__(self):
        return f"{env.FILE} ({', '.join(self.names)})"


class EnvAuth(auth.YouTubeAuth):
    def __init__(self, *_, api_key=None, **__):
        super().__init__(api_key=api_key)
        self.token_path = InEnv("YOUTUBE_REFRESH_TOKEN")
        self.client_secret_path = InEnv("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET")

    def _load_token(self):
        if self._credentials:
            return self._credentials
        if not (self.token_path.exists() and self.client_secret_path.exists()):
            return None
        return Credentials.from_authorized_user_info({  # without an access token it counts as expired, so the server renews it
            "client_id": env.get("YOUTUBE_CLIENT_ID"), "client_secret": env.get("YOUTUBE_CLIENT_SECRET"),
            "refresh_token": env.get("YOUTUBE_REFRESH_TOKEN"), "scopes": auth.SCOPES})

    def _save_token(self, creds):
        if creds.refresh_token and creds.refresh_token != env.get("YOUTUBE_REFRESH_TOKEN"):
            env.put("YOUTUBE_REFRESH_TOKEN", creds.refresh_token)

    def _invalidate_token_file(self):
        self._credentials = None


class EnvFlow(InstalledAppFlow):
    @classmethod
    def from_client_secrets_file(cls, _, scopes, **more):
        return cls.from_client_config({"installed": {
            "client_id": env.get("YOUTUBE_CLIENT_ID"), "client_secret": env.get("YOUTUBE_CLIENT_SECRET"), **GOOGLE}}, scopes, **more)


auth.YouTubeAuth, auth.InstalledAppFlow = EnvAuth, EnvFlow

from youtube_mcp.server import main  # noqa: E402

if __name__ == "__main__":
    main()
