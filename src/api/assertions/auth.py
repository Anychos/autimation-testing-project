from uuid import UUID

import allure

from src.api.assertions.base import assert_field_value
from src.api.schemas.auth import (
    GetUserMeResponse,
    LoginRequestSchema,
    LoginResponseSchema,
    RegisterRequestSchema,
    RegisterResponseSchema,
)


@allure.step("Валидация схемы ответа на запрос регистрации пользователя")
def assert_register_response(
    register_request: RegisterRequestSchema, register_response: RegisterResponseSchema
) -> None:
    assert_field_value(register_request.email, register_response.email, "email")


@allure.step("Валидация схемы ответа на запрос логина пользователя")
def assert_login_response(
    login_request: LoginRequestSchema,
    login_response: LoginResponseSchema,
    register_response_user_id: UUID,
) -> None:
    assert_field_value(register_response_user_id, login_response.id, "id")
    assert_field_value(login_request.email, login_response.email, "email")


@allure.step("Валидация схемы ответа на запрос получения текущего пользователя")
def assert_get_user_me_response(
    login_response: LoginResponseSchema, get_user_me_response: GetUserMeResponse
) -> None:
    assert_field_value(login_response.id, get_user_me_response.id, "id")
    assert_field_value(login_response.email, get_user_me_response.email, "email")
