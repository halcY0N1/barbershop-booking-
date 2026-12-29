from datetime import date, datetime

import httpx

from app.bot.config import bot_settings


class ApiError(Exception):
    """Ошибка от бэкенда: статус и текст из поля detail.
    status == 0 значит, что до бэкенда вообще не достучались."""

    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


class ApiClient:
    def __init__(self):
        self._client = httpx.AsyncClient(base_url=bot_settings.api_url, timeout=10)

    async def _request(self, method: str, url: str, **kwargs):
        try:
            resp = await self._client.request(method, url, **kwargs)
        except httpx.RequestError:
            raise ApiError(0, "Сервис записи сейчас недоступен, попробуйте позже")
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("detail", "Ошибка")
            except (ValueError, AttributeError):
                detail = "Ошибка"
            if not isinstance(detail, str):  # так выглядят ошибки валидации Pydantic
                detail = "Некорректные данные"
            raise ApiError(resp.status_code, detail)
        return resp.json()

    async def get_user_by_telegram(self, telegram_id: int) -> dict | None:
        try:
            return await self._request("GET", f"/users/by-telegram/{telegram_id}")
        except ApiError as e:
            if e.status == 404:
                return None
            raise

    async def register_user(self, full_name: str, phone: str, telegram_id: int) -> dict:
        return await self._request(
            "POST",
            "/users",
            json={"full_name": full_name, "phone": phone, "telegram_id": telegram_id},
        )

    async def get_barbers(self) -> list[dict]:
        return await self._request("GET", "/barbers")

    async def get_slots(self, barber_id: int, day: date) -> list[str]:
        return await self._request(
            "GET", f"/barbers/{barber_id}/slots", params={"day": day.isoformat()}
        )

    async def create_appointment(
        self, user_id: int, barber_id: int, service_id: int, start_at: datetime
    ) -> dict:
        return await self._request(
            "POST",
            "/appointments",
            json={
                "user_id": user_id,
                "barber_id": barber_id,
                "service_id": service_id,
                "start_at": start_at.isoformat(),
            },
        )

    async def list_appointments(self, user_id: int) -> list[dict]:
        return await self._request("GET", "/appointments", params={"user_id": user_id})

    async def cancel_appointment(self, appointment_id: int, user_id: int) -> dict:
        return await self._request(
            "POST", f"/appointments/{appointment_id}/cancel", params={"user_id": user_id}
        )

    async def close(self):
        await self._client.aclose()


api = ApiClient()