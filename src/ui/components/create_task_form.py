from datetime import date
from typing import Literal

import allure
from playwright.sync_api import Locator, Page, expect

from src.ui.components.base_form import BaseForm


class CreateTaskForm(BaseForm):
    def __init__(self, page: Page) -> None:
        super().__init__(page, form_box=page.get_by_test_id("task-dialog"))

        self.close_form_button = self.form_box.get_by_role(
            role="button", name="Close dialog"
        )

        self.save_button = self.form_box.get_by_test_id("task-save")
        self.cancel_button = self.form_box.get_by_test_id("task-cancel")

    def status_dropdown_option(
        self, status: Literal["todo", "in_progress", "done"]
    ) -> Locator:
        return self.input("task-status").locator(f"option[value='{status}']")

    @allure.step("Выбор даты выполнения задачи")
    def select_due_date(self, due_date: date) -> None:
        self.input("task-due-date").fill(due_date.isoformat())

    @allure.step("Заполнение формы создания задачи")
    def fill_form(
        self,
        title: str,
        description: str | None = None,
        status: Literal["todo", "in_progress", "done"] = "todo",
        due_date: date | None = None,
    ) -> None:
        self.input("task-title").fill(title)

        if description is not None:
            self.input("task-description").fill(description)

        self.input("task-status").select_option(status)

        if due_date is not None:
            self.input("task-due-date").fill(due_date.isoformat())

    @allure.step("Проверка отображения формы задачи")
    def check_visibility(self) -> None:
        expect(self.form_title).to_be_visible()
        expect(self.form_title).to_have_text("Create task")

        expect(self.title_subtext).to_be_visible()
        expect(self.title_subtext).to_have_text(
            "A clear next step makes all the difference."
        )

        expect(self.close_form_button).to_be_visible()

        expect(self.input_label("title")).to_be_visible()
        expect(self.input_label("title")).to_have_text("Title")

        expect(self.input("task-title")).to_be_visible()

        expect(self.input_label("description")).to_be_visible()
        expect(self.input_label("description")).to_have_text("Description")

        expect(self.input("task-description")).to_be_visible()

        expect(self.input_label("status")).to_be_visible()
        expect(self.input_label("status")).to_have_text("Status")

        expect(self.input("task-status")).to_be_visible()

        expect(self.input_label("due_date")).to_be_visible()
        expect(self.input_label("due_date")).to_have_text("Due date")

        expect(self.input("task-due-date")).to_be_visible()

        expect(self.cancel_button).to_be_visible()
        expect(self.save_button).to_be_visible()

    @allure.step("Проверка ошибки названия задачи")
    def check_title_error(self) -> None:
        message = "Use 3–100 characters after trimming spaces."
        self.check_field_error("title", message)

    @allure.step("Проверка формы создания задачи после ее закрытия")
    def check_closed_form(self) -> None:
        expect(self.form_box).to_be_hidden()

    @allure.step("Очистка названия задачи")
    def clear_title_input(self) -> None:
        self.input("task-title").clear()

    @allure.step("Очистка описания задачи")
    def clear_description_input(self) -> None:
        self.input("task-description").clear()

    @allure.step("Очистка даты выполнения задачи")
    def clear_due_date_input(self) -> None:
        self.input("task-due-date").clear()

    @allure.step("Закрытие формы задачи")
    def click_close(self) -> None:
        self.close_form_button.click()

    @allure.step("Сохранение задачи")
    def click_save(self) -> None:
        self.save_button.click()

    @allure.step("Отмена сохранения задачи")
    def click_cancel(self) -> None:
        self.cancel_button.click()
