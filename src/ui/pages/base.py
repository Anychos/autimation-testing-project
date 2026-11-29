import allure
from httpx import URL
from playwright.sync_api import Page, expect


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    @allure.step("Открытие страницы с URL: {url}")
    def open(self, url: URL) -> Page:
        self.page.goto(url)

    @allure.step("Обновление страницы")
    def reload(self) -> Page:
        self.page.reload()

    @allure.step("Проверка URL страницы")
    def check_current_page_url(self, expected_url: str) -> None:
        expect(self.page).to_have_url(expected_url)
