"""Remote API adapter. Stateless per CLI invocation: server keeps game state,
we persist card_id/guid in the session file and reattach on every call.

Endpoints (verified against arc_agi 0.9.9 remote_wrapper source):
  POST /api/scorecard/open   {tags, source_url?, opaque?}          -> {card_id}
  POST /api/scorecard/close  {card_id}                             -> scorecard json
  GET  /api/scorecard/{card_id}                                    -> scorecard json
  POST /api/cmd/RESET        {card_id, game_id, guid?}             -> frame json
  POST /api/cmd/ACTIONn      {game_id, guid, x?, y?}               -> frame json
  GET  /api/games/{game_id}                                        -> metadata
Retries with exponential backoff on 429 and 5xx.
"""

from __future__ import annotations

import os
import time

import numpy as np
import requests

from .adapter_base import Adapter, StepResult

DEFAULT_BASE_URL = "https://three.arcprize.org"
MAX_RETRIES = 5
BACKOFF_BASE_S = 1.0


class ApiAdapter(Adapter):
    def __init__(self, api_key: str | None = None, base_url: str | None = None,
                 card_id: str | None = None, guid: str | None = None,
                 tags: list | None = None, cookies: dict | None = None):
        # NOTE: server-side game state is sticky to both the API key and the
        # HTTP session cookies, so both are persisted in session.json
        # (via session_state) and restored here for stateless reattach.
        self.base_url = base_url or os.getenv("ARC_BASE_URL", DEFAULT_BASE_URL)
        self.api_key = api_key or os.getenv("ARC_API_KEY", "")
        if not self.api_key:
            # Same fallback the SDK uses: fetch an anonymous key.
            r = requests.get(f"{self.base_url}/api/games/anonkey",
                             headers={"Accept": "application/json"}, timeout=10)
            r.raise_for_status()
            self.api_key = str(r.json().get("api_key", ""))
            if not self.api_key:
                raise RuntimeError("ARC_API_KEY not set and anonymous key fetch failed")
        self.card_id = card_id
        self.guid = guid
        self.tags = tags or ["arc3-cc"]
        self.game_id = None
        self._session = requests.Session()
        self._session.headers.update({"X-Api-Key": self.api_key, "Accept": "application/json"})
        if cookies:
            self._session.cookies.update(cookies)

    # -- HTTP with backoff ------------------------------------------------
    def _request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}{path}"
        last_exc = None
        for attempt in range(MAX_RETRIES):
            try:
                resp = self._session.request(method, url, timeout=20, **kwargs)
            except requests.RequestException as e:
                last_exc = e
                time.sleep(BACKOFF_BASE_S * (2 ** attempt))
                continue
            if resp.status_code == 429 or resp.status_code >= 500:
                retry_after = resp.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else BACKOFF_BASE_S * (2 ** attempt)
                time.sleep(delay)
                last_exc = RuntimeError(f"HTTP {resp.status_code}: {resp.text[:200]}")
                continue
            if not resp.ok:
                raise RuntimeError(f"HTTP {resp.status_code} {method} {path}: {resp.text[:300]}")
            return resp.json()
        raise RuntimeError(f"API request {method} {path} failed after {MAX_RETRIES} retries: {last_exc}")

    # -- helpers -----------------------------------------------------------
    def _to_step_result(self, data: dict) -> StepResult:
        frames = [np.array(g, dtype=np.int16) for g in data.get("frame", [])]
        if not frames:
            raise RuntimeError(f"API returned empty frame (state={data.get('state')})")
        self.guid = data.get("guid", self.guid)
        return StepResult(
            grid=frames[-1],
            state=str(data.get("state", "NOT_PLAYED")),
            levels_completed=int(data.get("score", data.get("levels_completed", 0)) or 0),
            win_levels=int(data.get("win_score", data.get("win_levels", 0)) or 0),
            available_actions=list(data.get("available_actions", [])),
            full_reset=bool(data.get("full_reset", False)),
            raw_frames=frames,
        )

    # -- Adapter API -------------------------------------------------------
    def open_scorecard(self) -> str:
        data = self._request("POST", "/api/scorecard/open", json={"tags": self.tags})
        self.card_id = str(data["card_id"])
        return self.card_id

    def open(self, game_id: str) -> StepResult:
        # Resolve full game id (with version) from metadata.
        meta = self._request("GET", f"/api/games/{game_id}")
        self.game_id = meta.get("game_id", game_id)
        self._baseline = meta.get("baseline_actions") or None
        if self.card_id is None:
            self.open_scorecard()
        payload = {"card_id": self.card_id, "game_id": self.game_id}
        if self.guid:
            payload["guid"] = self.guid
        data = self._request("POST", "/api/cmd/RESET", json=payload)
        return self._to_step_result(data)

    def act(self, action: str, params: dict | None = None) -> StepResult:
        if self.guid is None:
            raise RuntimeError("no guid: open the environment first")
        if action == "RESET":
            payload = {"card_id": self.card_id, "game_id": self.game_id, "guid": self.guid}
            data = self._request("POST", "/api/cmd/RESET", json=payload)
            return self._to_step_result(data)
        payload = {"game_id": self.game_id, "guid": self.guid}
        if params:
            if "x" in params:
                payload["x"] = params["x"]
            if "y" in params:
                payload["y"] = params["y"]
        data = self._request("POST", f"/api/cmd/{action}", json=payload)
        return self._to_step_result(data)

    def baseline_actions(self) -> list | None:
        return getattr(self, "_baseline", None)

    def scorecard_info(self) -> dict:
        if not self.card_id:
            return {"backend": "api", "scorecard": None}
        data = self._request("GET", f"/api/scorecard/{self.card_id}")
        return {"backend": "api", "card_id": self.card_id,
                "url": f"{self.base_url}/scorecards/{self.card_id}", "scorecard": data}

    def close(self) -> dict | None:
        if self.card_id:
            return self._request("POST", "/api/scorecard/close", json={"card_id": self.card_id})
        return None

    def session_state(self) -> dict:
        return {"card_id": self.card_id, "guid": self.guid, "game_id": self.game_id,
                "base_url": self.base_url, "api_key": self.api_key,
                "cookies": requests.utils.dict_from_cookiejar(self._session.cookies),
                "baseline_actions": getattr(self, "_baseline", None)}
