import allure
from playwright.sync_api import Page, expect

from src.ui.components.base_form import BaseForm


class AuthForm(BaseForm):
    def __init__(self, page: Page) -> None:
        super().__init__(page, form_box=page.locator("div.auth-box"))

        self.auth_button = self.form_box.get_by_test_id("auth-submit")

        self.switch_form_text = self.form_box.locator("p.auth-switch")
        self.switch_form_link = self.form_box.get_by_test_id("auth-switch")

        self.success_login_message = self.form_box.locator("p.notice")

    @allure.step("Проверка отображения формы авторизации")
    def check_visibility(self, *, is_login_form: bool) -> None:
        expect(self.input_label("email")).to_be_visible()
        expect(self.input_label("email")).to_have_text("Email")

        expect(self.input("email")).to_be_visible()

        expect(self.input_label("password")).to_be_visible()
        expect(self.input_label("password")).to_have_text("Password")

        expect(self.input("password")).to_be_visible()

        expect(self.auth_button).to_be_visible()

        expect(self.switch_form_text).to_be_visible()

        if is_login_form == True:
            expect(self.form_title).to_be_visible()
            expect(self.form_title).to_have_text("Welcome back")

            expect(self.title_subtext).to_be_visible()
            expect(self.title_subtext).to_have_text("Let’s pick up where you left off.")

            expect(self.switch_form_text).to_have_text(
                "New to TaskFlow? Create an account"
            )

        if is_login_form == False:
            expect(self.form_title).to_be_visible()
            expect(self.form_title).to_have_text("Create your account")

            expect(self.title_subtext).to_be_visible()
            expect(self.title_subtext).to_have_text(
                "A fresh start for your everyday plans."
            )

            expect(self.input_label("confirmation")).to_be_visible()
            expect(self.input_label("confirmation")).to_have_text("Confirm password")

            expect(self.input("confirm-password")).to_be_visible()

            expect(self.switch_form_text).to_have_text(
                "Already have an account? Sign in"
            )

    def fill_form(
        self,
        email: str,
        password: str,
        confirm_password: str | None = None,
    ) -> None:
        with allure.step("Заполнение формы авторизации"):
            self.input("email").fill(email)
            self.input("password").fill(password)

            if confirm_password is not None:
                self.input("confirm-password").fill(confirm_password)

    @allure.step("Проверка ошибки поля email")
    def check_email_error(self) -> None:
        message = "Enter a valid email address."
        self.check_field_error("email", message)

    @allure.step("Проверка ошибки поля пароля")
    def check_password_error(self) -> None:
        message = "Use 8–64 characters."
        self.check_field_error("password", message)

    @allure.step("Проверка ошибки поля повторения пароля")
    def check_confirm_password_error(self) -> None:
        message = "Passwords do not match."
        self.check_field_error("confirmation", message)

    @allure.step("Очистка поля email")
    def clear_email_input(self) -> None:
        self.input("email").clear()

    @allure.step("Очистка поля пароля")
    def clear_password_input(self) -> None:
        self.input("password").clear()

    @allure.step("Очистка поля подтверждения пароля")
    def clear_confirm_password_input(self) -> None:
        self.input("confirm-password").clear()

    @allure.step("Отправка формы авторизации")
    def click_auth_button(self) -> None:
        self.auth_button.click()

    @allure.step("Переключение формы авторизации")
    def click_switch_form_link(self) -> None:
        self.switch_form_link.click()

    @allure.step("Проверка сообщения об успешной регистрации")
    def check_success_login_message(self) -> None:
        expect(self.success_login_message).to_be_visible()
        expect(self.success_login_message).to_have_text(
            "Account created. Sign in to continue."
        )
