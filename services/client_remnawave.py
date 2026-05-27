"""
Async Remnawave API client generated from OpenAPI schema.

- API-key auth via Authorization: Bearer <api_key> by default.
- Optional nginx protection cookie supported.
- Each generated method exposes path/query/body parameters explicitly.
- Endpoints for admin JWT login/passkeys/API-token management are intentionally omitted.

Install:
    pip install httpx

Example:
    import asyncio
    from remnawave_api_params import Remnawave

    async def main():
        client = Remnawave(
            base_url="https://panel.example.com",
            api_key="YOUR_API_KEY",
            nginx_cookie_name="HBkoEpuZ",
            nginx_cookie_value="icqlxuEG",
        )
        try:
            users = await client.get_all_users(size=25, start=0)
            print(users)
        finally:
            await client.close()

    asyncio.run(main())
"""

from __future__ import annotations

from typing import Any, Literal

import httpx

AuthMode = Literal["bearer", "raw", "x-api-key"]


class _NotGiven:
    pass


NOT_GIVEN = _NotGiven()


class RemnawaveError(Exception):
    """Base Remnawave client error."""


class RemnawaveHTTPError(RemnawaveError):
    """Raised when Remnawave returns HTTP 4xx/5xx."""

    def __init__(self, status_code: int, message: str, body: Any = None) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(f"Remnawave HTTP {status_code}: {message}")


class RemnawaveConnectionError(RemnawaveError):
    """Raised when connection/proxy/TLS transport fails before HTTP response."""


def _compact(data: dict[str, Any]) -> dict[str, Any]:
    """Remove parameters that were not passed to a method."""
    return {key: value for key, value in data.items() if value is not NOT_GIVEN}


class Remnawave:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        *,
        auth_mode: AuthMode = "bearer",
        nginx_cookie_name: str | None = None,
        nginx_cookie_value: str | None = None,
        timeout: float = 30.0,
        http2: bool = False,
        trust_env: bool = False,
        user_agent: str = "remnawave-python-client/1.0",
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.auth_mode = auth_mode
        self.nginx_cookie_name = nginx_cookie_name
        self.nginx_cookie_value = nginx_cookie_value
        self.timeout = timeout
        self.http2 = http2
        self.trust_env = trust_env
        self.user_agent = user_agent
        self.extra_headers = extra_headers or {}
        self._client = self._build_client()

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "User-Agent": self.user_agent,
        }
        if self.auth_mode == "bearer":
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.auth_mode == "raw":
            headers["Authorization"] = self.api_key
        elif self.auth_mode == "x-api-key":
            headers["X-API-Key"] = self.api_key
        else:
            raise ValueError(f"Unknown auth_mode: {self.auth_mode}")
        headers.update(self.extra_headers)
        return headers

    def _build_cookies(self) -> dict[str, str]:
        if self.nginx_cookie_name and self.nginx_cookie_value:
            return {self.nginx_cookie_name: self.nginx_cookie_value}
        return {}

    def _build_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            http2=self.http2,
            trust_env=self.trust_env,
            headers=self._build_headers(),
            cookies=self._build_cookies(),
        )

    async def __aenter__(self) -> "Remnawave":
        if self._client.is_closed:
            self._client = self._build_client()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | list[Any] | None = None,
        data: Any = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        try:
            response = await self._client.request(
                method=method.upper(),
                url=path,
                params=params,
                json=json,
                data=data,
                headers=headers,
            )
        except httpx.RemoteProtocolError as exc:
            raise RemnawaveConnectionError(
                "Server/proxy closed the connection without a valid HTTP response. "
                "If you use nginx cookie protection, pass nginx_cookie_name and "
                "nginx_cookie_value to Remnawave(...)."
            ) from exc
        except httpx.HTTPError as exc:
            raise RemnawaveConnectionError(str(exc)) from exc

        if response.status_code >= 400:
            body = self._parse_response(response)
            message = response.reason_phrase or "HTTP error"
            raise RemnawaveHTTPError(response.status_code, message, body)

        return self._parse_response(response)

    @staticmethod
    def _parse_response(response: httpx.Response) -> Any:
        if not response.content:
            return None
        content_type = response.headers.get("content-type", "").lower()
        if "application/json" in content_type:
            return response.json()
        text = response.text
        stripped = text.strip()
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                return response.json()
            except Exception:
                pass
        return text

    async def get(self, path: str, *, params: dict[str, Any] | None = None) -> Any:
        return await self.request("GET", path, params=params)

    async def post(self, path: str, *, json: dict[str, Any] | list[Any] | None = None) -> Any:
        return await self.request("POST", path, json=json)

    async def patch(self, path: str, *, json: dict[str, Any] | list[Any] | None = None) -> Any:
        return await self.request("PATCH", path, json=json)

    async def delete(self, path: str, *, json: dict[str, Any] | list[Any] | None = None) -> Any:
        return await self.request("DELETE", path, json=json)


    async def get_settings(self) -> Any:
        """Get Remnawave settings

HTTP: GET /api/remnawave-settings
Tag: Remnawave Settings Controller"""
        params = None
        return await self.get("/api/remnawave-settings", params=params)

    async def update_settings(
        self,
        *,
        passkey_settings: Any = NOT_GIVEN,
        oauth2_settings: Any = NOT_GIVEN,
        password_settings: Any = NOT_GIVEN,
        branding_settings: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update Remnawave settings

HTTP: PATCH /api/remnawave-settings
Tag: Remnawave Settings Controller
Body schema: UpdateRemnawaveSettingsRequestDto"""
        params = None
        body = _compact({
            "passkeySettings": passkey_settings,
            "oauth2Settings": oauth2_settings,
            "passwordSettings": password_settings,
            "brandingSettings": branding_settings,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/remnawave-settings", params=params, json=body)

    async def get_all_configs(self) -> Any:
        """Get all subscription page configs

HTTP: GET /api/subscription-page-configs
Tag: Subscription Page Configs Controller"""
        params = None
        return await self.get("/api/subscription-page-configs", params=params)

    async def update_config(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        config: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update subscription page config

HTTP: PATCH /api/subscription-page-configs
Tag: Subscription Page Configs Controller
Body schema: UpdateSubscriptionPageConfigRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "config": config,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/subscription-page-configs", params=params, json=body)

    async def create_config(
        self,
        *,
        name: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create subscription page config

HTTP: POST /api/subscription-page-configs
Tag: Subscription Page Configs Controller
Body schema: CreateSubscriptionPageConfigRequestDto"""
        params = None
        body = _compact({
            "name": name,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/subscription-page-configs", params=params, json=body)

    async def get_config_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get subscription page config by uuid

HTTP: GET /api/subscription-page-configs/{uuid}
Tag: Subscription Page Configs Controller"""
        params = None
        return await self.get(f"/api/subscription-page-configs/{uuid}", params=params)

    async def delete_config(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete subscription page config

HTTP: DELETE /api/subscription-page-configs/{uuid}
Tag: Subscription Page Configs Controller"""
        params = None
        return await self.request("DELETE", f"/api/subscription-page-configs/{uuid}", params=params)

    async def reorder_subscription_page_configs(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder subscription page configs

HTTP: POST /api/subscription-page-configs/actions/reorder
Tag: Subscription Page Configs Controller
Body schema: ReorderSubscriptionPageConfigsRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/subscription-page-configs/actions/reorder", params=params, json=body)

    async def clone_subscription_page_config(
        self,
        *,
        clone_from_uuid: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Clone subscription page config

HTTP: POST /api/subscription-page-configs/actions/clone
Tag: Subscription Page Configs Controller
Body schema: CloneSubscriptionPageConfigRequestDto"""
        params = None
        body = _compact({
            "cloneFromUuid": clone_from_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/subscription-page-configs/actions/clone", params=params, json=body)

    async def create_user(
        self,
        *,
        username: str,
        expire_at: str,
        status: Any = NOT_GIVEN,
        short_uuid: Any = NOT_GIVEN,
        trojan_password: Any = NOT_GIVEN,
        vless_uuid: Any = NOT_GIVEN,
        ss_password: Any = NOT_GIVEN,
        traffic_limit_bytes: Any = NOT_GIVEN,
        traffic_limit_strategy: Any = NOT_GIVEN,
        created_at: Any = NOT_GIVEN,
        last_traffic_reset_at: Any = NOT_GIVEN,
        description: Any = NOT_GIVEN,
        tag: Any = NOT_GIVEN,
        telegram_id: Any = NOT_GIVEN,
        email: Any = NOT_GIVEN,
        hwid_device_limit: Any = NOT_GIVEN,
        active_internal_squads: Any = NOT_GIVEN,
        uuid: Any = NOT_GIVEN,
        external_squad_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create a new user

HTTP: POST /api/users
Tag: Users Controller
Body schema: CreateUserRequestDto"""
        params = None
        body = _compact({
            "username": username,
            "status": status,
            "shortUuid": short_uuid,
            "trojanPassword": trojan_password,
            "vlessUuid": vless_uuid,
            "ssPassword": ss_password,
            "trafficLimitBytes": traffic_limit_bytes,
            "trafficLimitStrategy": traffic_limit_strategy,
            "expireAt": expire_at,
            "createdAt": created_at,
            "lastTrafficResetAt": last_traffic_reset_at,
            "description": description,
            "tag": tag,
            "telegramId": telegram_id,
            "email": email,
            "hwidDeviceLimit": hwid_device_limit,
            "activeInternalSquads": active_internal_squads,
            "uuid": uuid,
            "externalSquadUuid": external_squad_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users", params=params, json=body)

    async def update_user(
        self,
        *,
        username: Any = NOT_GIVEN,
        uuid: Any = NOT_GIVEN,
        status: Any = NOT_GIVEN,
        traffic_limit_bytes: Any = NOT_GIVEN,
        traffic_limit_strategy: Any = NOT_GIVEN,
        expire_at: Any = NOT_GIVEN,
        description: Any = NOT_GIVEN,
        tag: Any = NOT_GIVEN,
        telegram_id: Any = NOT_GIVEN,
        email: Any = NOT_GIVEN,
        hwid_device_limit: Any = NOT_GIVEN,
        active_internal_squads: Any = NOT_GIVEN,
        external_squad_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update a user by UUID or username

HTTP: PATCH /api/users
Tag: Users Controller
Body schema: UpdateUserRequestDto"""
        params = None
        body = _compact({
            "username": username,
            "uuid": uuid,
            "status": status,
            "trafficLimitBytes": traffic_limit_bytes,
            "trafficLimitStrategy": traffic_limit_strategy,
            "expireAt": expire_at,
            "description": description,
            "tag": tag,
            "telegramId": telegram_id,
            "email": email,
            "hwidDeviceLimit": hwid_device_limit,
            "activeInternalSquads": active_internal_squads,
            "externalSquadUuid": external_squad_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/users", params=params, json=body)

    async def get_all_users(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get all users

HTTP: GET /api/users
Tag: Users Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/users", params=params)

    async def delete_user(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete user

HTTP: DELETE /api/users/{uuid}
Tag: Users Controller"""
        params = None
        return await self.request("DELETE", f"/api/users/{uuid}", params=params)

    async def get_user_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get user by UUID

HTTP: GET /api/users/{uuid}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/{uuid}", params=params)

    async def get_all_tags(self) -> Any:
        """Get all existing user tags

HTTP: GET /api/users/tags
Tag: Users Controller"""
        params = None
        return await self.get("/api/users/tags", params=params)

    async def get_user_accessible_nodes(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get user accessible nodes

HTTP: GET /api/users/{uuid}/accessible-nodes
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/{uuid}/accessible-nodes", params=params)

    async def get_user_subscription_request_history(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get user subscription request history, recent 24 records

HTTP: GET /api/users/{uuid}/subscription-request-history
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/{uuid}/subscription-request-history", params=params)

    async def get_user_by_short_uuid(
        self,
        *,
        short_uuid: str,
    ) -> Any:
        """Get user by Short UUID

HTTP: GET /api/users/by-short-uuid/{shortUuid}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-short-uuid/{short_uuid}", params=params)

    async def get_user_by_username(
        self,
        *,
        username: str,
    ) -> Any:
        """Get user by username

HTTP: GET /api/users/by-username/{username}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-username/{username}", params=params)

    async def get_user_by_id(
        self,
        *,
        id: str,
    ) -> Any:
        """Get user by ID

HTTP: GET /api/users/by-id/{id}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-id/{id}", params=params)

    async def get_user_by_telegram_id(
        self,
        *,
        telegram_id: str,
    ) -> Any:
        """Get users by telegram ID

HTTP: GET /api/users/by-telegram-id/{telegramId}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-telegram-id/{telegram_id}", params=params)

    async def get_users_by_email(
        self,
        *,
        email: str,
    ) -> Any:
        """Get users by email

HTTP: GET /api/users/by-email/{email}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-email/{email}", params=params)

    async def get_users_by_tag(
        self,
        *,
        tag: str,
    ) -> Any:
        """Get users by tag

HTTP: GET /api/users/by-tag/{tag}
Tag: Users Controller"""
        params = None
        return await self.get(f"/api/users/by-tag/{tag}", params=params)

    async def revoke_user_subscription(
        self,
        *,
        uuid: str,
        revoke_only_passwords: Any = NOT_GIVEN,
        short_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Revoke user subscription

HTTP: POST /api/users/{uuid}/actions/revoke
Tag: Users Controller
Body schema: RevokeUserSubscriptionBodyDto"""
        params = None
        body = _compact({
            "revokeOnlyPasswords": revoke_only_passwords,
            "shortUuid": short_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", f"/api/users/{uuid}/actions/revoke", params=params, json=body)

    async def disable_user(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Disable user

HTTP: POST /api/users/{uuid}/actions/disable
Tag: Users Controller"""
        params = None
        return await self.request("POST", f"/api/users/{uuid}/actions/disable", params=params)

    async def enable_user(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Enable user

HTTP: POST /api/users/{uuid}/actions/enable
Tag: Users Controller"""
        params = None
        return await self.request("POST", f"/api/users/{uuid}/actions/enable", params=params)

    async def reset_user_traffic(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Reset user traffic

HTTP: POST /api/users/{uuid}/actions/reset-traffic
Tag: Users Controller"""
        params = None
        return await self.request("POST", f"/api/users/{uuid}/actions/reset-traffic", params=params)

    async def resolve_user(
        self,
        *,
        uuid: Any = NOT_GIVEN,
        id: Any = NOT_GIVEN,
        short_uuid: Any = NOT_GIVEN,
        username: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Resolve a user

HTTP: POST /api/users/resolve
Tag: Users Controller
Body schema: ResolveUserRequestBodyDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "id": id,
            "shortUuid": short_uuid,
            "username": username,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/resolve", params=params, json=body)

    async def bulk_delete_users_by_status(
        self,
        *,
        status: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk delete users by status

HTTP: POST /api/users/bulk/delete-by-status
Tag: Users Bulk Actions Controller
Body schema: BulkDeleteUsersByStatusRequestDto"""
        params = None
        body = _compact({
            "status": status,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/delete-by-status", params=params, json=body)

    async def bulk_delete_users(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk delete users by UUIDs

HTTP: POST /api/users/bulk/delete
Tag: Users Bulk Actions Controller
Body schema: BulkDeleteUsersRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/delete", params=params, json=body)

    async def bulk_revoke_users_subscription(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Revoke users subscription by User UUIDs

HTTP: POST /api/users/bulk/revoke-subscription
Tag: Users Bulk Actions Controller
Body schema: BulkRevokeUsersSubscriptionRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/revoke-subscription", params=params, json=body)

    async def bulk_reset_user_traffic(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk reset traffic users by UUIDs

HTTP: POST /api/users/bulk/reset-traffic
Tag: Users Bulk Actions Controller
Body schema: BulkResetTrafficUsersRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/reset-traffic", params=params, json=body)

    async def bulk_update_users(
        self,
        *,
        uuids: list[Any],
        fields: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk update users by UUIDs

HTTP: POST /api/users/bulk/update
Tag: Users Bulk Actions Controller
Body schema: BulkUpdateUsersRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "fields": fields,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/update", params=params, json=body)

    async def bulk_update_users_internal_squads(
        self,
        *,
        uuids: list[Any],
        active_internal_squads: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk update users internal squads by UUIDs

HTTP: POST /api/users/bulk/update-squads
Tag: Users Bulk Actions Controller
Body schema: BulkUpdateUsersSquadsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "activeInternalSquads": active_internal_squads,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/update-squads", params=params, json=body)

    async def bulk_extend_expiration_date(
        self,
        *,
        uuids: list[Any],
        extend_days: int,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk Extend Users Expiration Date

HTTP: POST /api/users/bulk/extend-expiration-date
Tag: Users Bulk Actions Controller
Body schema: BulkExtendExpirationDateRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "extendDays": extend_days,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/extend-expiration-date", params=params, json=body)

    async def bulk_update_all_users(
        self,
        *,
        status: Any = NOT_GIVEN,
        traffic_limit_bytes: Any = NOT_GIVEN,
        traffic_limit_strategy: Any = NOT_GIVEN,
        expire_at: Any = NOT_GIVEN,
        description: Any = NOT_GIVEN,
        telegram_id: Any = NOT_GIVEN,
        email: Any = NOT_GIVEN,
        tag: Any = NOT_GIVEN,
        hwid_device_limit: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk update all users

HTTP: POST /api/users/bulk/all/update
Tag: Users Bulk Actions Controller
Body schema: BulkAllUpdateUsersRequestDto"""
        params = None
        body = _compact({
            "status": status,
            "trafficLimitBytes": traffic_limit_bytes,
            "trafficLimitStrategy": traffic_limit_strategy,
            "expireAt": expire_at,
            "description": description,
            "telegramId": telegram_id,
            "email": email,
            "tag": tag,
            "hwidDeviceLimit": hwid_device_limit,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/all/update", params=params, json=body)

    async def bulk_all_reset_user_traffic(self) -> Any:
        """Bulk Reset All Users Traffic

HTTP: POST /api/users/bulk/all/reset-traffic
Tag: Users Bulk Actions Controller"""
        params = None
        return await self.request("POST", "/api/users/bulk/all/reset-traffic", params=params)

    async def bulk_all_extend_expiration_date(
        self,
        *,
        extend_days: int,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Bulk Extend All Users Expiration Date

HTTP: POST /api/users/bulk/all/extend-expiration-date
Tag: Users Bulk Actions Controller
Body schema: BulkAllExtendExpirationDateRequestDto"""
        params = None
        body = _compact({
            "extendDays": extend_days,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/users/bulk/all/extend-expiration-date", params=params, json=body)

    async def get_subscription_info_by_short_uuid(
        self,
        *,
        short_uuid: str,
    ) -> Any:
        """Get Subscription Info by Short UUID

HTTP: GET /api/sub/{shortUuid}/info
Tag: [Public] Subscription Controller"""
        params = None
        return await self.get(f"/api/sub/{short_uuid}/info", params=params)

    async def get_subscription(
        self,
        *,
        short_uuid: str,
    ) -> Any:
        """SubscriptionController_getSubscription

HTTP: GET /api/sub/{shortUuid}
Tag: [Public] Subscription Controller"""
        params = None
        return await self.get(f"/api/sub/{short_uuid}", params=params)

    async def get_subscription_by_client_type(
        self,
        *,
        client_type: str,
        short_uuid: str,
    ) -> Any:
        """SubscriptionController_getSubscriptionByClientType

HTTP: GET /api/sub/{shortUuid}/{clientType}
Tag: [Public] Subscription Controller"""
        params = None
        return await self.get(f"/api/sub/{short_uuid}/{client_type}", params=params)

    async def get_all_subscriptions(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get all subscriptions

HTTP: GET /api/subscriptions
Tag: [Protected] Subscriptions Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/subscriptions", params=params)

    async def get_subscription_by_username(
        self,
        *,
        username: str,
    ) -> Any:
        """Get subscription by username

HTTP: GET /api/subscriptions/by-username/{username}
Tag: [Protected] Subscriptions Controller"""
        params = None
        return await self.get(f"/api/subscriptions/by-username/{username}", params=params)

    async def get_subscription_by_short_uuid_protected(
        self,
        *,
        short_uuid: str,
    ) -> Any:
        """Get subscription by short uuid (protected route)

HTTP: GET /api/subscriptions/by-short-uuid/{shortUuid}
Tag: [Protected] Subscriptions Controller"""
        params = None
        return await self.get(f"/api/subscriptions/by-short-uuid/{short_uuid}", params=params)

    async def get_subscription_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get subscription by uuid

HTTP: GET /api/subscriptions/by-uuid/{uuid}
Tag: [Protected] Subscriptions Controller"""
        params = None
        return await self.get(f"/api/subscriptions/by-uuid/{uuid}", params=params)

    async def get_raw_subscription_by_short_uuid(
        self,
        *,
        short_uuid: str,
        with_disabled_hosts: Any = NOT_GIVEN,
    ) -> Any:
        """Get Raw Subscription by Short UUID

HTTP: GET /api/subscriptions/by-short-uuid/{shortUuid}/raw
Tag: [Protected] Subscriptions Controller"""
        params = _compact({
            "withDisabledHosts": with_disabled_hosts,
        })
        return await self.get(f"/api/subscriptions/by-short-uuid/{short_uuid}/raw", params=params)

    async def get_subpage_config_by_short_uuid(
        self,
        *,
        short_uuid: str,
        request_headers: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Get Subpage Config by Short UUID

HTTP: GET /api/subscriptions/subpage-config/{shortUuid}
Tag: [Protected] Subscriptions Controller
Body schema: GetSubpageConfigByShortUuidRequestBodyDto"""
        params = None
        body = _compact({
            "requestHeaders": request_headers,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("GET", f"/api/subscriptions/subpage-config/{short_uuid}", params=params, json=body)

    async def get_connection_keys_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get connection keys (base64 format) by uuid

HTTP: GET /api/subscriptions/connection-keys/{uuid}
Tag: [Protected] Subscriptions Controller"""
        params = None
        return await self.get(f"/api/subscriptions/connection-keys/{uuid}", params=params)

    async def get_all_templates(self) -> Any:
        """Get all subscription templates (wihout content)

HTTP: GET /api/subscription-templates
Tag: Subscription Template Controller"""
        params = None
        return await self.get("/api/subscription-templates", params=params)

    async def update_template(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        template_json: Any = NOT_GIVEN,
        encoded_template_yaml: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update subscription template

HTTP: PATCH /api/subscription-templates
Tag: Subscription Template Controller
Body schema: UpdateTemplateRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "templateJson": template_json,
            "encodedTemplateYaml": encoded_template_yaml,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/subscription-templates", params=params, json=body)

    async def create_template(
        self,
        *,
        name: str,
        template_type: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create subscription template

HTTP: POST /api/subscription-templates
Tag: Subscription Template Controller
Body schema: CreateSubscriptionTemplateRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "templateType": template_type,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/subscription-templates", params=params, json=body)

    async def get_template_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get subscription template by uuid

HTTP: GET /api/subscription-templates/{uuid}
Tag: Subscription Template Controller"""
        params = None
        return await self.get(f"/api/subscription-templates/{uuid}", params=params)

    async def delete_template(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete subscription template

HTTP: DELETE /api/subscription-templates/{uuid}
Tag: Subscription Template Controller"""
        params = None
        return await self.request("DELETE", f"/api/subscription-templates/{uuid}", params=params)

    async def reorder_subscription_templates(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder subscription templates

HTTP: POST /api/subscription-templates/actions/reorder
Tag: Subscription Template Controller
Body schema: ReorderSubscriptionTemplatesRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/subscription-templates/actions/reorder", params=params, json=body)

    async def get_config_profiles(self) -> Any:
        """Get config profiles

HTTP: GET /api/config-profiles
Tag: Config Profiles Controller"""
        params = None
        return await self.get("/api/config-profiles", params=params)

    async def create_config_profile(
        self,
        *,
        name: str,
        config: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create config profile

HTTP: POST /api/config-profiles
Tag: Config Profiles Controller
Body schema: CreateConfigProfileRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "config": config,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/config-profiles", params=params, json=body)

    async def update_config_profile(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        config: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update Core Config in specific config profile

HTTP: PATCH /api/config-profiles
Tag: Config Profiles Controller
Body schema: UpdateConfigProfileRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "config": config,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/config-profiles", params=params, json=body)

    async def get_all_inbounds(self) -> Any:
        """Get all inbounds from all config profiles

HTTP: GET /api/config-profiles/inbounds
Tag: Config Profiles Controller"""
        params = None
        return await self.get("/api/config-profiles/inbounds", params=params)

    async def get_inbounds_by_profile_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get inbounds by profile uuid

HTTP: GET /api/config-profiles/{uuid}/inbounds
Tag: Config Profiles Controller"""
        params = None
        return await self.get(f"/api/config-profiles/{uuid}/inbounds", params=params)

    async def get_config_profile_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get config profile by uuid

HTTP: GET /api/config-profiles/{uuid}
Tag: Config Profiles Controller"""
        params = None
        return await self.get(f"/api/config-profiles/{uuid}", params=params)

    async def delete_config_profile_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete config profile

HTTP: DELETE /api/config-profiles/{uuid}
Tag: Config Profiles Controller"""
        params = None
        return await self.request("DELETE", f"/api/config-profiles/{uuid}", params=params)

    async def get_computed_config_profile_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get computed config profile by uuid

HTTP: GET /api/config-profiles/{uuid}/computed-config
Tag: Config Profiles Controller"""
        params = None
        return await self.get(f"/api/config-profiles/{uuid}/computed-config", params=params)

    async def reorder_config_profiles(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder config profiles

HTTP: POST /api/config-profiles/actions/reorder
Tag: Config Profiles Controller
Body schema: ReorderConfigProfilesRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/config-profiles/actions/reorder", params=params, json=body)

    async def get_snippets(self) -> Any:
        """Get snippets

HTTP: GET /api/snippets
Tag: Snippets Controller"""
        params = None
        return await self.get("/api/snippets", params=params)

    async def delete_snippet_by_name(
        self,
        *,
        name: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Delete snippet

HTTP: DELETE /api/snippets
Tag: Snippets Controller
Body schema: DeleteSnippetRequestDto"""
        params = None
        body = _compact({
            "name": name,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("DELETE", "/api/snippets", params=params, json=body)

    async def create_snippet(
        self,
        *,
        name: str,
        snippet: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create snippet

HTTP: POST /api/snippets
Tag: Snippets Controller
Body schema: CreateSnippetRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "snippet": snippet,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/snippets", params=params, json=body)

    async def update_snippet(
        self,
        *,
        name: str,
        snippet: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update snippet

HTTP: PATCH /api/snippets
Tag: Snippets Controller
Body schema: UpdateSnippetRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "snippet": snippet,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/snippets", params=params, json=body)

    async def get_internal_squads(self) -> Any:
        """Get all internal squads

HTTP: GET /api/internal-squads
Tag: Internal Squads Controller"""
        params = None
        return await self.get("/api/internal-squads", params=params)

    async def create_internal_squad(
        self,
        *,
        name: str,
        inbounds: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create internal squad

HTTP: POST /api/internal-squads
Tag: Internal Squads Controller
Body schema: CreateInternalSquadRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "inbounds": inbounds,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/internal-squads", params=params, json=body)

    async def update_internal_squad(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        inbounds: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update internal squad

HTTP: PATCH /api/internal-squads
Tag: Internal Squads Controller
Body schema: UpdateInternalSquadRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "inbounds": inbounds,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/internal-squads", params=params, json=body)

    async def get_internal_squad_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get internal squad by uuid

HTTP: GET /api/internal-squads/{uuid}
Tag: Internal Squads Controller"""
        params = None
        return await self.get(f"/api/internal-squads/{uuid}", params=params)

    async def delete_internal_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete internal squad

HTTP: DELETE /api/internal-squads/{uuid}
Tag: Internal Squads Controller"""
        params = None
        return await self.request("DELETE", f"/api/internal-squads/{uuid}", params=params)

    async def get_internal_squad_accessible_nodes(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get internal squad accessible nodes

HTTP: GET /api/internal-squads/{uuid}/accessible-nodes
Tag: Internal Squads Controller"""
        params = None
        return await self.get(f"/api/internal-squads/{uuid}/accessible-nodes", params=params)

    async def add_users_to_internal_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Add all users to internal squad

HTTP: POST /api/internal-squads/{uuid}/bulk-actions/add-users
Tag: Internal Squads Controller"""
        params = None
        return await self.request("POST", f"/api/internal-squads/{uuid}/bulk-actions/add-users", params=params)

    async def remove_users_from_internal_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete users from internal squad

HTTP: DELETE /api/internal-squads/{uuid}/bulk-actions/remove-users
Tag: Internal Squads Controller"""
        params = None
        return await self.request("DELETE", f"/api/internal-squads/{uuid}/bulk-actions/remove-users", params=params)

    async def reorder_internal_squads(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder internal squads

HTTP: POST /api/internal-squads/actions/reorder
Tag: Internal Squads Controller
Body schema: ReorderInternalSquadsRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/internal-squads/actions/reorder", params=params, json=body)

    async def get_external_squads(self) -> Any:
        """Get all external squads

HTTP: GET /api/external-squads
Tag: External Squads Controller"""
        params = None
        return await self.get("/api/external-squads", params=params)

    async def create_external_squad(
        self,
        *,
        name: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create external squad

HTTP: POST /api/external-squads
Tag: External Squads Controller
Body schema: CreateExternalSquadRequestDto"""
        params = None
        body = _compact({
            "name": name,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/external-squads", params=params, json=body)

    async def update_external_squad(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        templates: Any = NOT_GIVEN,
        subscription_settings: Any = NOT_GIVEN,
        host_overrides: Any = NOT_GIVEN,
        response_headers: Any = NOT_GIVEN,
        hwid_settings: Any = NOT_GIVEN,
        custom_remarks: Any = NOT_GIVEN,
        subpage_config_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update external squad

HTTP: PATCH /api/external-squads
Tag: External Squads Controller
Body schema: UpdateExternalSquadRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "templates": templates,
            "subscriptionSettings": subscription_settings,
            "hostOverrides": host_overrides,
            "responseHeaders": response_headers,
            "hwidSettings": hwid_settings,
            "customRemarks": custom_remarks,
            "subpageConfigUuid": subpage_config_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/external-squads", params=params, json=body)

    async def get_external_squad_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get external squad by uuid

HTTP: GET /api/external-squads/{uuid}
Tag: External Squads Controller"""
        params = None
        return await self.get(f"/api/external-squads/{uuid}", params=params)

    async def delete_external_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete external squad

HTTP: DELETE /api/external-squads/{uuid}
Tag: External Squads Controller"""
        params = None
        return await self.request("DELETE", f"/api/external-squads/{uuid}", params=params)

    async def add_users_to_external_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Add all users to external squad

HTTP: POST /api/external-squads/{uuid}/bulk-actions/add-users
Tag: External Squads Controller"""
        params = None
        return await self.request("POST", f"/api/external-squads/{uuid}/bulk-actions/add-users", params=params)

    async def remove_users_from_external_squad(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete users from external squad

HTTP: DELETE /api/external-squads/{uuid}/bulk-actions/remove-users
Tag: External Squads Controller"""
        params = None
        return await self.request("DELETE", f"/api/external-squads/{uuid}/bulk-actions/remove-users", params=params)

    async def reorder_external_squads(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder external squads

HTTP: POST /api/external-squads/actions/reorder
Tag: External Squads Controller
Body schema: ReorderExternalSquadsRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/external-squads/actions/reorder", params=params, json=body)

    async def generate_key(self) -> Any:
        """Get SECRET_KEY for Remnawave Node

HTTP: GET /api/keygen
Tag: Keygen Controller"""
        params = None
        return await self.get("/api/keygen", params=params)

    async def get_all_nodes_tags(self) -> Any:
        """Get all existing nodes tags

HTTP: GET /api/nodes/tags
Tag: Nodes Controller"""
        params = None
        return await self.get("/api/nodes/tags", params=params)

    async def create_node(
        self,
        *,
        name: str,
        address: str,
        config_profile: dict[str, Any],
        port: Any = NOT_GIVEN,
        is_traffic_tracking_active: Any = NOT_GIVEN,
        traffic_limit_bytes: Any = NOT_GIVEN,
        notify_percent: Any = NOT_GIVEN,
        traffic_reset_day: Any = NOT_GIVEN,
        country_code: Any = NOT_GIVEN,
        consumption_multiplier: Any = NOT_GIVEN,
        provider_uuid: Any = NOT_GIVEN,
        tags: Any = NOT_GIVEN,
        active_plugin_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create a new node

HTTP: POST /api/nodes
Tag: Nodes Controller
Body schema: CreateNodeRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "address": address,
            "port": port,
            "isTrafficTrackingActive": is_traffic_tracking_active,
            "trafficLimitBytes": traffic_limit_bytes,
            "notifyPercent": notify_percent,
            "trafficResetDay": traffic_reset_day,
            "countryCode": country_code,
            "consumptionMultiplier": consumption_multiplier,
            "configProfile": config_profile,
            "providerUuid": provider_uuid,
            "tags": tags,
            "activePluginUuid": active_plugin_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes", params=params, json=body)

    async def get_all_nodes(self) -> Any:
        """Get all nodes

HTTP: GET /api/nodes
Tag: Nodes Controller"""
        params = None
        return await self.get("/api/nodes", params=params)

    async def update_node(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        address: Any = NOT_GIVEN,
        port: Any = NOT_GIVEN,
        is_traffic_tracking_active: Any = NOT_GIVEN,
        traffic_limit_bytes: Any = NOT_GIVEN,
        notify_percent: Any = NOT_GIVEN,
        traffic_reset_day: Any = NOT_GIVEN,
        country_code: Any = NOT_GIVEN,
        consumption_multiplier: Any = NOT_GIVEN,
        config_profile: Any = NOT_GIVEN,
        provider_uuid: Any = NOT_GIVEN,
        tags: Any = NOT_GIVEN,
        active_plugin_uuid: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update node

HTTP: PATCH /api/nodes
Tag: Nodes Controller
Body schema: UpdateNodeRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "address": address,
            "port": port,
            "isTrafficTrackingActive": is_traffic_tracking_active,
            "trafficLimitBytes": traffic_limit_bytes,
            "notifyPercent": notify_percent,
            "trafficResetDay": traffic_reset_day,
            "countryCode": country_code,
            "consumptionMultiplier": consumption_multiplier,
            "configProfile": config_profile,
            "providerUuid": provider_uuid,
            "tags": tags,
            "activePluginUuid": active_plugin_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/nodes", params=params, json=body)

    async def get_one_node(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get node by UUID

HTTP: GET /api/nodes/{uuid}
Tag: Nodes Controller"""
        params = None
        return await self.get(f"/api/nodes/{uuid}", params=params)

    async def delete_node(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete a node

HTTP: DELETE /api/nodes/{uuid}
Tag: Nodes Controller"""
        params = None
        return await self.request("DELETE", f"/api/nodes/{uuid}", params=params)

    async def enable_node(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Enable a node

HTTP: POST /api/nodes/{uuid}/actions/enable
Tag: Nodes Controller"""
        params = None
        return await self.request("POST", f"/api/nodes/{uuid}/actions/enable", params=params)

    async def disable_node(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Disable a node

HTTP: POST /api/nodes/{uuid}/actions/disable
Tag: Nodes Controller"""
        params = None
        return await self.request("POST", f"/api/nodes/{uuid}/actions/disable", params=params)

    async def restart_node(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Restart node

HTTP: POST /api/nodes/{uuid}/actions/restart
Tag: Nodes Controller"""
        params = None
        return await self.request("POST", f"/api/nodes/{uuid}/actions/restart", params=params)

    async def reset_node_traffic(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Reset Node Traffic

HTTP: POST /api/nodes/{uuid}/actions/reset-traffic
Tag: Nodes Controller"""
        params = None
        return await self.request("POST", f"/api/nodes/{uuid}/actions/reset-traffic", params=params)

    async def restart_all_nodes(
        self,
        *,
        force_restart: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Restart all nodes

HTTP: POST /api/nodes/actions/restart-all
Tag: Nodes Controller
Body schema: RestartAllNodesRequestBodyDto"""
        params = None
        body = _compact({
            "forceRestart": force_restart,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes/actions/restart-all", params=params, json=body)

    async def reorder_nodes(
        self,
        *,
        nodes: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder nodes

HTTP: POST /api/nodes/actions/reorder
Tag: Nodes Controller
Body schema: ReorderNodeRequestDto"""
        params = None
        body = _compact({
            "nodes": nodes,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes/actions/reorder", params=params, json=body)

    async def profile_modification(
        self,
        *,
        uuids: list[Any],
        config_profile: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Modify Inbounds & Profile for many nodes

HTTP: POST /api/nodes/bulk-actions/profile-modification
Tag: Nodes Controller
Body schema: ProfileModificationRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "configProfile": config_profile,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes/bulk-actions/profile-modification", params=params, json=body)

    async def bulk_nodes_actions(
        self,
        *,
        uuids: list[Any],
        action: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Perform actions for many nodes

HTTP: POST /api/nodes/bulk-actions
Tag: Nodes Controller
Body schema: BulkNodesActionsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "action": action,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes/bulk-actions", params=params, json=body)

    async def bulk_nodes_update(
        self,
        *,
        uuids: list[Any],
        fields: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update many nodes

HTTP: POST /api/nodes/bulk-actions/update
Tag: Nodes Controller
Body schema: BulkNodesUpdateRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "fields": fields,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/nodes/bulk-actions/update", params=params, json=body)

    async def get_torrent_blocker_reports(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get Torrent Blocker Reports

HTTP: GET /api/node-plugins/torrent-blocker
Tag: Node Plugins Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/node-plugins/torrent-blocker", params=params)

    async def get_torrent_blocker_reports_stats(self) -> Any:
        """Get Torrent Blocker Reports Stats

HTTP: GET /api/node-plugins/torrent-blocker/stats
Tag: Node Plugins Controller"""
        params = None
        return await self.get("/api/node-plugins/torrent-blocker/stats", params=params)

    async def truncate_torrent_blocker_reports(self) -> Any:
        """Truncate Torrent Blocker Reports

HTTP: DELETE /api/node-plugins/torrent-blocker/truncate
Tag: Node Plugins Controller"""
        params = None
        return await self.request("DELETE", "/api/node-plugins/torrent-blocker/truncate", params=params)

    async def node_plugin_get_all_configs(self) -> Any:
        """Get all Node Plugins

HTTP: GET /api/node-plugins
Tag: Node Plugins Controller"""
        params = None
        return await self.get("/api/node-plugins", params=params)

    async def node_plugin_update_config(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        plugin_config: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update Node Plugin

HTTP: PATCH /api/node-plugins
Tag: Node Plugins Controller
Body schema: UpdateNodePluginRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "pluginConfig": plugin_config,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/node-plugins", params=params, json=body)

    async def node_plugin_create_config(
        self,
        *,
        name: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create Node Plugin

HTTP: POST /api/node-plugins
Tag: Node Plugins Controller
Body schema: CreateNodePluginRequestDto"""
        params = None
        body = _compact({
            "name": name,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/node-plugins", params=params, json=body)

    async def node_plugin_get_config_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get Node Plugin by uuid

HTTP: GET /api/node-plugins/{uuid}
Tag: Node Plugins Controller"""
        params = None
        return await self.get(f"/api/node-plugins/{uuid}", params=params)

    async def node_plugin_delete_config(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete Node Plugin

HTTP: DELETE /api/node-plugins/{uuid}
Tag: Node Plugins Controller"""
        params = None
        return await self.request("DELETE", f"/api/node-plugins/{uuid}", params=params)

    async def reorder_node_plugins(
        self,
        *,
        items: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder Node Plugins

HTTP: POST /api/node-plugins/actions/reorder
Tag: Node Plugins Controller
Body schema: ReorderNodePluginsRequestDto"""
        params = None
        body = _compact({
            "items": items,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/node-plugins/actions/reorder", params=params, json=body)

    async def clone_node_plugin(
        self,
        *,
        clone_from_uuid: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Clone Node Plugin

HTTP: POST /api/node-plugins/actions/clone
Tag: Node Plugins Controller
Body schema: CloneNodePluginRequestDto"""
        params = None
        body = _compact({
            "cloneFromUuid": clone_from_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/node-plugins/actions/clone", params=params, json=body)

    async def plugin_executor(
        self,
        *,
        command: Any,
        target_nodes: Any,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Execute command on node plugins

HTTP: POST /api/node-plugins/executor
Tag: Node Plugins Controller
Body schema: PluginExecutorRequestDto"""
        params = None
        body = _compact({
            "command": command,
            "targetNodes": target_nodes,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/node-plugins/executor", params=params, json=body)

    async def get_all_host_tags(self) -> Any:
        """Get all existing host tags

HTTP: GET /api/hosts/tags
Tag: Hosts Controller"""
        params = None
        return await self.get("/api/hosts/tags", params=params)

    async def create_host(
        self,
        *,
        inbound: dict[str, Any],
        remark: str,
        address: str,
        port: int,
        path: Any = NOT_GIVEN,
        sni: Any = NOT_GIVEN,
        host: Any = NOT_GIVEN,
        alpn: Any = NOT_GIVEN,
        fingerprint: Any = NOT_GIVEN,
        is_disabled: Any = NOT_GIVEN,
        security_layer: Any = NOT_GIVEN,
        x_http_extra_params: Any = NOT_GIVEN,
        mux_params: Any = NOT_GIVEN,
        sockopt_params: Any = NOT_GIVEN,
        final_mask: Any = NOT_GIVEN,
        server_description: Any = NOT_GIVEN,
        tag: Any = NOT_GIVEN,
        is_hidden: Any = NOT_GIVEN,
        override_sni_from_address: Any = NOT_GIVEN,
        keep_sni_blank: Any = NOT_GIVEN,
        allow_insecure: Any = NOT_GIVEN,
        vless_route_id: Any = NOT_GIVEN,
        shuffle_host: Any = NOT_GIVEN,
        mihomo_x25519: Any = NOT_GIVEN,
        nodes: Any = NOT_GIVEN,
        xray_json_template_uuid: Any = NOT_GIVEN,
        excluded_internal_squads: Any = NOT_GIVEN,
        exclude_from_subscription_types: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create a new host

HTTP: POST /api/hosts
Tag: Hosts Controller
Body schema: CreateHostRequestDto"""
        params = None
        body = _compact({
            "inbound": inbound,
            "remark": remark,
            "address": address,
            "port": port,
            "path": path,
            "sni": sni,
            "host": host,
            "alpn": alpn,
            "fingerprint": fingerprint,
            "isDisabled": is_disabled,
            "securityLayer": security_layer,
            "xHttpExtraParams": x_http_extra_params,
            "muxParams": mux_params,
            "sockoptParams": sockopt_params,
            "finalMask": final_mask,
            "serverDescription": server_description,
            "tag": tag,
            "isHidden": is_hidden,
            "overrideSniFromAddress": override_sni_from_address,
            "keepSniBlank": keep_sni_blank,
            "allowInsecure": allow_insecure,
            "vlessRouteId": vless_route_id,
            "shuffleHost": shuffle_host,
            "mihomoX25519": mihomo_x25519,
            "nodes": nodes,
            "xrayJsonTemplateUuid": xray_json_template_uuid,
            "excludedInternalSquads": excluded_internal_squads,
            "excludeFromSubscriptionTypes": exclude_from_subscription_types,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts", params=params, json=body)

    async def update_host(
        self,
        *,
        uuid: str,
        inbound: Any = NOT_GIVEN,
        remark: Any = NOT_GIVEN,
        address: Any = NOT_GIVEN,
        port: Any = NOT_GIVEN,
        path: Any = NOT_GIVEN,
        sni: Any = NOT_GIVEN,
        host: Any = NOT_GIVEN,
        alpn: Any = NOT_GIVEN,
        fingerprint: Any = NOT_GIVEN,
        is_disabled: Any = NOT_GIVEN,
        security_layer: Any = NOT_GIVEN,
        x_http_extra_params: Any = NOT_GIVEN,
        mux_params: Any = NOT_GIVEN,
        sockopt_params: Any = NOT_GIVEN,
        final_mask: Any = NOT_GIVEN,
        server_description: Any = NOT_GIVEN,
        tag: Any = NOT_GIVEN,
        is_hidden: Any = NOT_GIVEN,
        override_sni_from_address: Any = NOT_GIVEN,
        keep_sni_blank: Any = NOT_GIVEN,
        vless_route_id: Any = NOT_GIVEN,
        allow_insecure: Any = NOT_GIVEN,
        shuffle_host: Any = NOT_GIVEN,
        mihomo_x25519: Any = NOT_GIVEN,
        nodes: Any = NOT_GIVEN,
        xray_json_template_uuid: Any = NOT_GIVEN,
        excluded_internal_squads: Any = NOT_GIVEN,
        exclude_from_subscription_types: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update a host

HTTP: PATCH /api/hosts
Tag: Hosts Controller
Body schema: UpdateHostRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "inbound": inbound,
            "remark": remark,
            "address": address,
            "port": port,
            "path": path,
            "sni": sni,
            "host": host,
            "alpn": alpn,
            "fingerprint": fingerprint,
            "isDisabled": is_disabled,
            "securityLayer": security_layer,
            "xHttpExtraParams": x_http_extra_params,
            "muxParams": mux_params,
            "sockoptParams": sockopt_params,
            "finalMask": final_mask,
            "serverDescription": server_description,
            "tag": tag,
            "isHidden": is_hidden,
            "overrideSniFromAddress": override_sni_from_address,
            "keepSniBlank": keep_sni_blank,
            "vlessRouteId": vless_route_id,
            "allowInsecure": allow_insecure,
            "shuffleHost": shuffle_host,
            "mihomoX25519": mihomo_x25519,
            "nodes": nodes,
            "xrayJsonTemplateUuid": xray_json_template_uuid,
            "excludedInternalSquads": excluded_internal_squads,
            "excludeFromSubscriptionTypes": exclude_from_subscription_types,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/hosts", params=params, json=body)

    async def get_all_hosts(self) -> Any:
        """Get all hosts

HTTP: GET /api/hosts
Tag: Hosts Controller"""
        params = None
        return await self.get("/api/hosts", params=params)

    async def get_one_host(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get a host by UUID

HTTP: GET /api/hosts/{uuid}
Tag: Hosts Controller"""
        params = None
        return await self.get(f"/api/hosts/{uuid}", params=params)

    async def delete_host(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete a host by UUID

HTTP: DELETE /api/hosts/{uuid}
Tag: Hosts Controller"""
        params = None
        return await self.request("DELETE", f"/api/hosts/{uuid}", params=params)

    async def reorder_hosts(
        self,
        *,
        hosts: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Reorder hosts

HTTP: POST /api/hosts/actions/reorder
Tag: Hosts Controller
Body schema: ReorderHostRequestDto"""
        params = None
        body = _compact({
            "hosts": hosts,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/actions/reorder", params=params, json=body)

    async def delete_hosts(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Delete hosts by UUIDs

HTTP: POST /api/hosts/bulk/delete
Tag: Hosts Bulk Actions Controller
Body schema: BulkDeleteHostsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/bulk/delete", params=params, json=body)

    async def disable_hosts(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Disable hosts by UUIDs

HTTP: POST /api/hosts/bulk/disable
Tag: Hosts Bulk Actions Controller
Body schema: BulkDisableHostsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/bulk/disable", params=params, json=body)

    async def enable_hosts(
        self,
        *,
        uuids: list[Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Enable hosts by UUIDs

HTTP: POST /api/hosts/bulk/enable
Tag: Hosts Bulk Actions Controller
Body schema: BulkEnableHostsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/bulk/enable", params=params, json=body)

    async def set_inbound_to_hosts(
        self,
        *,
        uuids: list[Any],
        config_profile_uuid: str,
        config_profile_inbound_uuid: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Set inbound to hosts by UUIDs

HTTP: POST /api/hosts/bulk/set-inbound
Tag: Hosts Bulk Actions Controller
Body schema: SetInboundToManyHostsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "configProfileUuid": config_profile_uuid,
            "configProfileInboundUuid": config_profile_inbound_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/bulk/set-inbound", params=params, json=body)

    async def set_port_to_hosts(
        self,
        *,
        uuids: list[Any],
        port: int,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Set port to hosts by UUIDs

HTTP: POST /api/hosts/bulk/set-port
Tag: Hosts Bulk Actions Controller
Body schema: SetPortToManyHostsRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "port": port,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hosts/bulk/set-port", params=params, json=body)

    async def get_node_user_usage(
        self,
        *,
        start: str,
        end: str,
        uuid: str,
    ) -> Any:
        """Get Node User Usage by Range and Node UUID (Legacy)

HTTP: GET /api/bandwidth-stats/nodes/{uuid}/users/legacy
Tag: Bandwidth Stats Controller"""
        params = _compact({
            "start": start,
            "end": end,
        })
        return await self.get(f"/api/bandwidth-stats/nodes/{uuid}/users/legacy", params=params)

    async def get_stats_node_users_usage(
        self,
        *,
        top_users_limit: float,
        start: str,
        end: str,
        uuid: str,
    ) -> Any:
        """Get Node Users Usage by Node UUID

HTTP: GET /api/bandwidth-stats/nodes/{uuid}/users
Tag: Bandwidth Stats Controller"""
        params = _compact({
            "topUsersLimit": top_users_limit,
            "start": start,
            "end": end,
        })
        return await self.get(f"/api/bandwidth-stats/nodes/{uuid}/users", params=params)

    async def get_user_usage_by_range(
        self,
        *,
        start: str,
        end: str,
        uuid: str,
    ) -> Any:
        """Get User Usage by Range (Legacy)

HTTP: GET /api/bandwidth-stats/users/{uuid}/legacy
Tag: Bandwidth Stats Controller"""
        params = _compact({
            "start": start,
            "end": end,
        })
        return await self.get(f"/api/bandwidth-stats/users/{uuid}/legacy", params=params)

    async def get_stats_nodes_usage(
        self,
        *,
        top_nodes_limit: float,
        start: str,
        end: str,
        uuid: str,
    ) -> Any:
        """Get User Usage by Range

HTTP: GET /api/bandwidth-stats/users/{uuid}
Tag: Bandwidth Stats Controller"""
        params = _compact({
            "topNodesLimit": top_nodes_limit,
            "start": start,
            "end": end,
        })
        return await self.get(f"/api/bandwidth-stats/users/{uuid}", params=params)

    async def hwid_user_devices_get_all_users(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get all HWID devices

HTTP: GET /api/hwid/devices
Tag: HWID User Devices Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/hwid/devices", params=params)

    async def create_user_hwid_device(
        self,
        *,
        hwid: str,
        user_uuid: str,
        platform: Any = NOT_GIVEN,
        os_version: Any = NOT_GIVEN,
        device_model: Any = NOT_GIVEN,
        user_agent: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create a user HWID device

HTTP: POST /api/hwid/devices
Tag: HWID User Devices Controller
Body schema: CreateUserHwidDeviceRequestDto"""
        params = None
        body = _compact({
            "hwid": hwid,
            "userUuid": user_uuid,
            "platform": platform,
            "osVersion": os_version,
            "deviceModel": device_model,
            "userAgent": user_agent,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hwid/devices", params=params, json=body)

    async def delete_user_hwid_device(
        self,
        *,
        user_uuid: str,
        hwid: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Delete a user HWID device

HTTP: POST /api/hwid/devices/delete
Tag: HWID User Devices Controller
Body schema: DeleteUserHwidDeviceRequestDto"""
        params = None
        body = _compact({
            "userUuid": user_uuid,
            "hwid": hwid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hwid/devices/delete", params=params, json=body)

    async def delete_all_user_hwid_devices(
        self,
        *,
        user_uuid: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Delete all user HWID devices

HTTP: POST /api/hwid/devices/delete-all
Tag: HWID User Devices Controller
Body schema: DeleteAllUserHwidDevicesRequestDto"""
        params = None
        body = _compact({
            "userUuid": user_uuid,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/hwid/devices/delete-all", params=params, json=body)

    async def get_hwid_devices_stats(self) -> Any:
        """Get HWID devices stats

HTTP: GET /api/hwid/devices/stats
Tag: HWID User Devices Controller"""
        params = None
        return await self.get("/api/hwid/devices/stats", params=params)

    async def get_top_users_by_hwid_devices(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get top users by HWID devices

HTTP: GET /api/hwid/devices/top-users
Tag: HWID User Devices Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/hwid/devices/top-users", params=params)

    async def get_user_hwid_devices(
        self,
        *,
        user_uuid: str,
    ) -> Any:
        """Get user HWID devices

HTTP: GET /api/hwid/devices/{userUuid}
Tag: HWID User Devices Controller"""
        params = None
        return await self.get(f"/api/hwid/devices/{user_uuid}", params=params)

    async def nodes_usage_history_get_stats_nodes_usage(
        self,
        *,
        top_nodes_limit: float,
        start: str,
        end: str,
    ) -> Any:
        """Get Nodes Usage by Range

HTTP: GET /api/bandwidth-stats/nodes
Tag: Bandwidth Stats Controller"""
        params = _compact({
            "topNodesLimit": top_nodes_limit,
            "start": start,
            "end": end,
        })
        return await self.get("/api/bandwidth-stats/nodes", params=params)

    async def get_infra_providers(self) -> Any:
        """Get all infra providers

HTTP: GET /api/infra-billing/providers
Tag: Infra Billing Controller"""
        params = None
        return await self.get("/api/infra-billing/providers", params=params)

    async def create_infra_provider(
        self,
        *,
        name: str,
        favicon_link: Any = NOT_GIVEN,
        login_url: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create infra provider

HTTP: POST /api/infra-billing/providers
Tag: Infra Billing Controller
Body schema: CreateInfraProviderRequestDto"""
        params = None
        body = _compact({
            "name": name,
            "faviconLink": favicon_link,
            "loginUrl": login_url,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/infra-billing/providers", params=params, json=body)

    async def update_infra_provider(
        self,
        *,
        uuid: str,
        name: Any = NOT_GIVEN,
        favicon_link: Any = NOT_GIVEN,
        login_url: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update infra provider

HTTP: PATCH /api/infra-billing/providers
Tag: Infra Billing Controller
Body schema: UpdateInfraProviderRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "name": name,
            "faviconLink": favicon_link,
            "loginUrl": login_url,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/infra-billing/providers", params=params, json=body)

    async def get_infra_provider_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get infra provider by uuid

HTTP: GET /api/infra-billing/providers/{uuid}
Tag: Infra Billing Controller"""
        params = None
        return await self.get(f"/api/infra-billing/providers/{uuid}", params=params)

    async def delete_infra_provider_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete infra provider by uuid

HTTP: DELETE /api/infra-billing/providers/{uuid}
Tag: Infra Billing Controller"""
        params = None
        return await self.request("DELETE", f"/api/infra-billing/providers/{uuid}", params=params)

    async def create_infra_billing_history_record(
        self,
        *,
        provider_uuid: str,
        amount: float,
        billed_at: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create infra billing history

HTTP: POST /api/infra-billing/history
Tag: Infra Billing Controller
Body schema: CreateInfraBillingHistoryRecordRequestDto"""
        params = None
        body = _compact({
            "providerUuid": provider_uuid,
            "amount": amount,
            "billedAt": billed_at,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/infra-billing/history", params=params, json=body)

    async def get_infra_billing_history_records(self) -> Any:
        """Get infra billing history

HTTP: GET /api/infra-billing/history
Tag: Infra Billing Controller"""
        params = None
        return await self.get("/api/infra-billing/history", params=params)

    async def delete_infra_billing_history_record_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete infra billing history

HTTP: DELETE /api/infra-billing/history/{uuid}
Tag: Infra Billing Controller"""
        params = None
        return await self.request("DELETE", f"/api/infra-billing/history/{uuid}", params=params)

    async def get_billing_nodes(self) -> Any:
        """Get infra billing nodes

HTTP: GET /api/infra-billing/nodes
Tag: Infra Billing Controller"""
        params = None
        return await self.get("/api/infra-billing/nodes", params=params)

    async def update_infra_billing_node(
        self,
        *,
        uuids: list[Any],
        next_billing_at: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update infra billing nodes

HTTP: PATCH /api/infra-billing/nodes
Tag: Infra Billing Controller
Body schema: UpdateInfraBillingNodeRequestDto"""
        params = None
        body = _compact({
            "uuids": uuids,
            "nextBillingAt": next_billing_at,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/infra-billing/nodes", params=params, json=body)

    async def create_infra_billing_node(
        self,
        *,
        provider_uuid: str,
        node_uuid: str,
        next_billing_at: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Create infra billing node

HTTP: POST /api/infra-billing/nodes
Tag: Infra Billing Controller
Body schema: CreateInfraBillingNodeRequestDto"""
        params = None
        body = _compact({
            "providerUuid": provider_uuid,
            "nodeUuid": node_uuid,
            "nextBillingAt": next_billing_at,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/infra-billing/nodes", params=params, json=body)

    async def delete_infra_billing_node_by_uuid(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Delete infra billing node

HTTP: DELETE /api/infra-billing/nodes/{uuid}
Tag: Infra Billing Controller"""
        params = None
        return await self.request("DELETE", f"/api/infra-billing/nodes/{uuid}", params=params)

    async def get_subscription_request_history(
        self,
        *,
        size: Any = NOT_GIVEN,
        start: Any = NOT_GIVEN,
    ) -> Any:
        """Get all subscription request history

HTTP: GET /api/subscription-request-history
Tag: Subscription Request History Controller"""
        params = _compact({
            "size": size,
            "start": start,
        })
        return await self.get("/api/subscription-request-history", params=params)

    async def get_subscription_request_history_stats(self) -> Any:
        """Get subscription request history stats

HTTP: GET /api/subscription-request-history/stats
Tag: Subscription Request History Controller"""
        params = None
        return await self.get("/api/subscription-request-history/stats", params=params)

    async def get_metadata(self) -> Any:
        """Get Remnawave Information

HTTP: GET /api/system/metadata
Tag: System Controller"""
        params = None
        return await self.get("/api/system/metadata", params=params)

    async def get_stats(self) -> Any:
        """Get Stats

HTTP: GET /api/system/stats
Tag: System Controller"""
        params = None
        return await self.get("/api/system/stats", params=params)

    async def get_bandwidth_stats(self) -> Any:
        """Get Bandwidth Stats

HTTP: GET /api/system/stats/bandwidth
Tag: System Controller"""
        params = None
        return await self.get("/api/system/stats/bandwidth", params=params)

    async def get_nodes_statistics(self) -> Any:
        """Get Nodes Statistics

HTTP: GET /api/system/stats/nodes
Tag: System Controller"""
        params = None
        return await self.get("/api/system/stats/nodes", params=params)

    async def get_remnawave_health(self) -> Any:
        """Get Remnawave Health

HTTP: GET /api/system/health
Tag: System Controller"""
        params = None
        return await self.get("/api/system/health", params=params)

    async def get_nodes_metrics(self) -> Any:
        """Get Nodes Metrics

HTTP: GET /api/system/nodes/metrics
Tag: System Controller"""
        params = None
        return await self.get("/api/system/nodes/metrics", params=params)

    async def get_x25519_keypairs(self) -> Any:
        """Generate 30 X25519 keypairs

HTTP: GET /api/system/tools/x25519/generate
Tag: System Controller"""
        params = None
        return await self.get("/api/system/tools/x25519/generate", params=params)

    async def encrypt_happ_crypto_link(
        self,
        *,
        link_to_encrypt: str,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Encrypt Happ Crypto Link

HTTP: POST /api/system/tools/happ/encrypt
Tag: System Controller
Body schema: EncryptHappCryptoLinkRequestDto"""
        params = None
        body = _compact({
            "linkToEncrypt": link_to_encrypt,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/system/tools/happ/encrypt", params=params, json=body)

    async def debug_srr_matcher(
        self,
        *,
        response_rules: dict[str, Any],
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Test SRR Matcher

HTTP: POST /api/system/testers/srr-matcher
Tag: System Controller
Body schema: DebugSrrMatcherRequestDto"""
        params = None
        body = _compact({
            "responseRules": response_rules,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/system/testers/srr-matcher", params=params, json=body)

    async def get_recap(self) -> Any:
        """Get Recap

HTTP: GET /api/system/stats/recap
Tag: System Controller"""
        params = None
        return await self.get("/api/system/stats/recap", params=params)

    async def subscription_settings_get_settings(self) -> Any:
        """Get subscription settings

HTTP: GET /api/subscription-settings
Tag: Subscription Settings Controller"""
        params = None
        return await self.get("/api/subscription-settings", params=params)

    async def subscription_settings_update_settings(
        self,
        *,
        uuid: str,
        profile_title: Any = NOT_GIVEN,
        support_link: Any = NOT_GIVEN,
        profile_update_interval: Any = NOT_GIVEN,
        is_profile_webpage_url_enabled: Any = NOT_GIVEN,
        serve_json_at_base_subscription: Any = NOT_GIVEN,
        happ_announce: Any = NOT_GIVEN,
        happ_routing: Any = NOT_GIVEN,
        is_show_custom_remarks: Any = NOT_GIVEN,
        custom_remarks: Any = NOT_GIVEN,
        custom_response_headers: Any = NOT_GIVEN,
        randomize_hosts: Any = NOT_GIVEN,
        response_rules: Any = NOT_GIVEN,
        hwid_settings: Any = NOT_GIVEN,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Update subscription settings

HTTP: PATCH /api/subscription-settings
Tag: Subscription Settings Controller
Body schema: UpdateSubscriptionSettingsRequestDto"""
        params = None
        body = _compact({
            "uuid": uuid,
            "profileTitle": profile_title,
            "supportLink": support_link,
            "profileUpdateInterval": profile_update_interval,
            "isProfileWebpageUrlEnabled": is_profile_webpage_url_enabled,
            "serveJsonAtBaseSubscription": serve_json_at_base_subscription,
            "happAnnounce": happ_announce,
            "happRouting": happ_routing,
            "isShowCustomRemarks": is_show_custom_remarks,
            "customRemarks": custom_remarks,
            "customResponseHeaders": custom_response_headers,
            "randomizeHosts": randomize_hosts,
            "responseRules": response_rules,
            "hwidSettings": hwid_settings,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("PATCH", "/api/subscription-settings", params=params, json=body)

    async def fetch_user_ips(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Request IP List for User

HTTP: POST /api/ip-control/fetch-ips/{uuid}
Tag: IP Management Controller"""
        params = None
        return await self.request("POST", f"/api/ip-control/fetch-ips/{uuid}", params=params)

    async def get_fetch_ips_result(
        self,
        *,
        job_id: str,
    ) -> Any:
        """Get IP List Result by Job ID

HTTP: GET /api/ip-control/fetch-ips/result/{jobId}
Tag: IP Management Controller"""
        params = None
        return await self.get(f"/api/ip-control/fetch-ips/result/{job_id}", params=params)

    async def drop_connections(
        self,
        *,
        drop_by: Any,
        target_nodes: Any,
        extra_body: dict[str, Any] | None = None,
    ) -> Any:
        """Drop Connections for Users or IPs

HTTP: POST /api/ip-control/drop-connections
Tag: IP Management Controller
Body schema: DropConnectionsRequestDto"""
        params = None
        body = _compact({
            "dropBy": drop_by,
            "targetNodes": target_nodes,
        })
        if extra_body:
            body.update(extra_body)
        return await self.request("POST", "/api/ip-control/drop-connections", params=params, json=body)

    async def fetch_users_ips(
        self,
        *,
        node_uuid: str,
    ) -> Any:
        """Request Users IPs List for Node

HTTP: POST /api/ip-control/fetch-users-ips/{nodeUuid}
Tag: IP Management Controller"""
        params = None
        return await self.request("POST", f"/api/ip-control/fetch-users-ips/{node_uuid}", params=params)

    async def get_fetch_users_ips_result(
        self,
        *,
        job_id: str,
    ) -> Any:
        """Get Users IPs List Result by Job ID

HTTP: GET /api/ip-control/fetch-users-ips/result/{jobId}
Tag: IP Management Controller"""
        params = None
        return await self.get(f"/api/ip-control/fetch-users-ips/result/{job_id}", params=params)

    async def get_user_metadata(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get user metadata

HTTP: GET /api/metadata/user/{uuid}
Tag: Metadata Controller"""
        params = None
        return await self.get(f"/api/metadata/user/{uuid}", params=params)

    async def get_node_metadata(
        self,
        *,
        uuid: str,
    ) -> Any:
        """Get node metadata

HTTP: GET /api/metadata/node/{uuid}
Tag: Metadata Controller"""
        params = None
        return await self.get(f"/api/metadata/node/{uuid}", params=params)


# Backwards-compatible alias if you prefer English-ish SDK name.
RemnawaveClient = Remnawave