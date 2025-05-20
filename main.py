import sys

from PyQt6.QtCore import Qt
from PyQt6.QtSql import (
    QSqlDatabase, QSqlTableModel, QSqlQuery,
    QSqlRelationalTableModel, QSqlRelation
)
from PyQt6.QtWidgets import QApplication, QMainWindow

from table_report import TableReportDialog
from customer_statitstics import CustomerStatisticsDialog
from order_add import OrderAddDialog
from order_delete import OrderDeleteDialog
from order_edit import OrderEditDialog
from table_report_2 import TableReportDialog2
from ui.main_window import Ui_main_window


class MainWindow(QMainWindow, Ui_main_window):
    database: QSqlDatabase
    query: QSqlQuery
    current_model_admin: QSqlTableModel
    current_model_user: QSqlTableModel
    models_admin: dict[str, QSqlTableModel] = dict()
    models_user: dict[str, QSqlTableModel] = dict()

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        # self.stacked_widget.setCurrentWidget(self.page_login)
        self.stacked_widget.setCurrentWidget(self.page_user)
        self.label_login_error.setVisible(False)
        self.button_login.clicked.connect(
            self.__on_click_button_login
        )
        self.__init_database_connection()
        self.__init_database_models_admin()
        self.__prepare_table_view_admin()
        self.__prepare_buttons_admin()
        self.__init_database_models_user()
        self.__prepare_table_view_user()
        self.__change_widgets_user("Клиенты")
        self.__prepare_spin_box_widgets()
        self.__prepare_date_edit_widgets()
        self.__prepare_buttons_user()
        self.edit_search_user.move(10, 10)
        self.label_search_by_price_1.move(10, 10)
        self.spin_box_priced_from.move(115, 10)
        self.label_search_by_price_2.move(195, 10)
        self.spin_box_priced_to.move(215, 10)
        self.edit_search_user.textEdited.connect(
            self.__on_edit_search_user_text_edited
        )
        self.spin_box_priced_from.textChanged.connect(
            self.__on_spin_box_price_text_changed
        )
        self.spin_box_priced_to.textChanged.connect(
            self.__on_spin_box_price_text_changed
        )
        self.date_edit_order_from.dateChanged.connect(
            self.__on_date_edit_order_date_changed
        )
        self.date_edit_order_to.dateChanged.connect(
            self.__on_date_edit_order_date_changed
        )
        self.button_report_user.clicked.connect(
            self.__on_click_button_report_user
        )
        self.button_report_user_2.clicked.connect(
            self.__on_click_button_report_user_2
        )

    def __on_click_button_login(self):
        if (self.edit_login.text() == "admin" and
                self.edit_password.text() == "admin"):
            self.stacked_widget.setCurrentWidget(self.page_admin)
        elif (self.edit_login.text() == "user" and
              self.edit_password.text() == "user"):
            self.stacked_widget.setCurrentWidget(self.page_user)
        else:
            self.label_login_error.setVisible(True)

    def __init_database_connection(self):
        self.database = QSqlDatabase.addDatabase("QPSQL")
        self.database.setHostName("localhost")
        self.database.setUserName("postgres")
        self.database.setPassword("123")
        if not self.database.open():
            print(self.database.lastError().text())
        self.query = QSqlQuery(self.database)

    def __init_database_models_admin(self):
        model = QSqlRelationalTableModel(None, self.database)
        model.setTable("orders_view")
        model.setJoinMode(QSqlRelationalTableModel.JoinMode.LeftJoin)
        model.setSort(0, Qt.SortOrder.AscendingOrder)
        model.setRelation(
            1, QSqlRelation("customers", "id", "first_name")
        )
        model.setRelation(
            2, QSqlRelation("payment_methods", "id", "name")
        )
        model.setRelation(
            3, QSqlRelation("couriers", "id", "name")
        )
        model.select()
        self.__set_model_headers(model, "Заказы")
        self.models_admin["orders_view"] = model
        self.combo_box_admin.addItem("orders_view")

        # model = QSqlRelationalTableModel(None, self.database)
        # model.setTable("books_orders_view")
        # model.setJoinMode(QSqlRelationalTableModel.JoinMode.LeftJoin)
        # model.setSort(0, Qt.SortOrder.AscendingOrder)
        # model.setRelation(
        #     1, QSqlRelation("customers", "id", "first_name")
        # )
        # model.setRelation(
        #     2, QSqlRelation("books", "id", "name")
        # )
        # model.select()
        # self.models["books_orders_view"] = model
        # self.combo_box_admin.addItem("books_orders_view")

        self.query.exec("select * from pg_tables "
                        "where schemaname='public'")
        table_names = list()
        while self.query.next():
            table_names.append(self.query.value(1))
        table_names.sort()
        for table_name in table_names:
            model = QSqlTableModel(None, self.database)
            model.setTable(table_name)
            model.select()
            self.models_admin[table_name] = model
            self.combo_box_admin.addItem(table_name)

    def __prepare_table_view_admin(self):
        self.combo_box_admin.currentTextChanged.connect(
            self.__on_combo_tables_admin_text_changed
        )
        model = self.models_admin["orders_view"]
        self.table_view_admin.setModel(model)
        self.current_model_admin = model

    def __on_combo_tables_admin_text_changed(self, table_name: str):
        model = self.models_admin[table_name]
        model.refresh()
        self.table_view_admin.setModel(model)
        self.current_model_admin = model
        self.__change_buttons_admin_visible(
            table_name == "orders_view"
        )

    def __change_buttons_admin_visible(self, visible: bool):
        self.button_add_admin.setVisible(visible)
        self.button_edit_admin.setVisible(visible)
        self.button_delete_admin.setVisible(visible)

    def __prepare_buttons_admin(self):
        self.button_refresh_admin.clicked.connect(
            self.__on_click_button_refresh_admin
        )
        self.button_add_admin.clicked.connect(
            self.__on_click_button_add_admin
        )
        self.button_edit_admin.clicked.connect(
            self.__on_click_button_edit_admin
        )
        self.button_delete_admin.clicked.connect(
            self.__on_click_button_delete_admin
        )

    def __on_click_button_refresh_admin(self):
        self.current_model_admin.refresh()

    def __on_click_button_add_admin(self):
        if self.current_model_admin.tableName() == "orders_view":
            dialog = OrderAddDialog(self.database)
            dialog.exec()
            self.current_model_admin.refresh()

    def __on_click_button_edit_admin(self):
        if self.current_model_admin.tableName() == "orders_view":
            index = self.table_view_admin.currentIndex()
            if index.sibling(index.row(), 0).data():
                dialog = OrderEditDialog(self.database, [
                    index.sibling(index.row(), 0).data(),
                    index.sibling(index.row(), 1).data(),
                    index.sibling(index.row(), 2).data(),
                    index.sibling(index.row(), 3).data()
                ])
                dialog.exec()
                self.current_model_admin.refresh()

    def __on_click_button_delete_admin(self):
        if self.current_model_admin.tableName() == "orders_view":
            index = self.table_view_admin.currentIndex()
            order_id = index.sibling(index.row(), 0).data()
            if order_id:
                dialog = OrderDeleteDialog(self.database, order_id)
                dialog.exec()
                self.current_model_admin.refresh()

    def __init_database_models_user(self):
        model = QSqlTableModel(None, self.database)
        model.setTable("customers")
        model.setSort(0, Qt.SortOrder.AscendingOrder)
        model.select()
        self.__set_model_headers(model, "Клиенты")
        self.models_user["Клиенты"] = model
        self.combo_box_user.addItem("Клиенты")

        model = QSqlRelationalTableModel(None, self.database)
        model.setTable("books")
        model.setSort(0, Qt.SortOrder.AscendingOrder)
        model.setRelation(
            3, QSqlRelation("categories", "id", "name")
        )
        model.setRelation(
            4, QSqlRelation("publishers", "id", "name")
        )
        model.select()
        self.__set_model_headers(model, "Книги")
        self.models_user["Книги"] = model
        self.combo_box_user.addItem("Книги")

        model = QSqlRelationalTableModel(None, self.database)
        model.setTable("orders_view")
        model.setJoinMode(QSqlRelationalTableModel.JoinMode.LeftJoin)
        model.setSort(0, Qt.SortOrder.AscendingOrder)
        model.setRelation(
            1, QSqlRelation("customers", "id", "first_name")
        )
        model.setRelation(
            2, QSqlRelation("payment_methods", "id", "name")
        )
        model.setRelation(
            3, QSqlRelation("couriers", "id", "name")
        )
        model.select()
        self.__set_model_headers(model, "Заказы")
        self.models_user["Заказы"] = model
        self.combo_box_user.addItem("Заказы")

    def __prepare_table_view_user(self):
        self.combo_box_user.currentTextChanged.connect(
            self.__on_combo_tables_user_text_changed
        )
        model = self.models_user["Клиенты"]
        self.table_view_user.setModel(model)
        self.current_model_user = model

    def __on_combo_tables_user_text_changed(self, table_name: str):
        model = self.models_user[table_name]
        model.refresh()
        self.table_view_user.setModel(model)
        self.current_model_user = model
        self.edit_search_user.clear()
        placeholder_text = ""
        button_text = ""
        button_text_2 = ""
        if table_name == "Клиенты":
            placeholder_text = "Поиск по фамилии клиента"
            button_text = "Статистика клиента"
            self.__change_widgets_user("Клиенты")
        elif table_name == "Книги":
            button_text = "Отзывы на книгу"
            button_text_2 = "Топ книг"
            self.__change_spin_box_widgets_values()
            self.__change_widgets_user("Книги")
        elif table_name == "Заказы":
            button_text = "Состав заказа"
            button_text_2 = "Выручка"
            self.__change_date_edit_widgets_values()
            self.__change_widgets_user("Заказы")
        self.edit_search_user.setPlaceholderText(placeholder_text)
        self.button_report_user.setText(button_text)
        self.button_report_user_2.setText(button_text_2)

    def __change_widgets_user(self, table_name: str):
        is_customers = table_name == "Клиенты"
        is_books = table_name == "Книги"
        is_orders = table_name == "Заказы"
        self.edit_search_user.setVisible(is_customers)
        self.label_search_by_price_1.setVisible(is_books)
        self.label_search_by_price_2.setVisible(is_books)
        self.spin_box_priced_from.setVisible(is_books)
        self.spin_box_priced_to.setVisible(is_books)
        self.label_search_by_date_1.setVisible(is_orders)
        self.label_search_by_date_2.setVisible(is_orders)
        self.date_edit_order_from.setVisible(is_orders)
        self.date_edit_order_to.setVisible(is_orders)
        self.button_report_user_2.setVisible(is_books or is_orders)

    def __change_spin_box_widgets_values(self):
        self.spin_box_priced_from.setValue(
            self.spin_box_priced_from.minimum()
        )
        self.spin_box_priced_to.setValue(
            self.spin_box_priced_to.maximum()
        )

    def __change_date_edit_widgets_values(self):
        self.date_edit_order_from.setDate(
            self.date_edit_order_from.minimumDate()
        )
        self.date_edit_order_to.setDate(
            self.date_edit_order_to.maximumDate()
        )

    def __prepare_spin_box_widgets(self):
        min_price, max_price = 0, 0
        self.query.exec("select min(price) from books")
        if self.query.next():
            min_price = self.query.value(0)
        self.query.exec("select max(price) from books")
        if self.query.next():
            max_price = self.query.value(0)
        self.spin_box_priced_from.setMinimum(min_price)
        self.spin_box_priced_from.setMaximum(max_price)
        self.spin_box_priced_to.setMinimum(min_price)
        self.spin_box_priced_to.setMaximum(max_price)

    def __prepare_date_edit_widgets(self):
        min_date_time, max_date_time = None, None
        self.query.exec("select min(time) from orders")
        if self.query.next():
            min_date_time = self.query.value(0)
        self.query.exec("select max(time) from orders")
        if self.query.next():
            max_date_time = self.query.value(0)
        min_date = min_date_time.date()
        max_date = max_date_time.date()
        self.date_edit_order_from.setMinimumDate(min_date)
        self.date_edit_order_from.setMaximumDate(max_date)
        self.date_edit_order_to.setMinimumDate(min_date)
        self.date_edit_order_to.setMaximumDate(max_date)

    def __prepare_buttons_user(self):
        self.button_refresh_user.clicked.connect(
            self.__on_click_button_refresh_user
        )

    def __on_click_button_refresh_user(self):
        self.edit_search_user.clear()
        self.table_view_user.setModel(self.current_model_user)
        self.current_model_user.refresh()
        self.__change_spin_box_widgets_values()
        self.__change_date_edit_widgets_values()

    def __on_edit_search_user_text_edited(self):
        if self.combo_box_user.currentText() == "Клиенты":
            model = QSqlRelationalTableModel(None, self.database)
            model.setTable("customers")
            model.setFilter(
                f"last_name ilike '{self.edit_search_user.text()}%'"
            )
            model.setSort(0, Qt.SortOrder.AscendingOrder)
            model.select()
            self.__set_model_headers(model, "Клиенты")
            self.table_view_user.setModel(model)

    def __on_spin_box_price_text_changed(self):
        if self.combo_box_user.currentText() == "Книги":
            model = QSqlRelationalTableModel(None, self.database)
            model.setTable("books")
            model.setFilter(
                f"price >= {self.spin_box_priced_from.text()} and "
                f"price <= {self.spin_box_priced_to.text()}"
            )
            model.setSort(0, Qt.SortOrder.AscendingOrder)
            model.setRelation(
                3, QSqlRelation("categories", "id", "name")
            )
            model.setRelation(
                4, QSqlRelation("publishers", "id", "name")
            )
            model.select()
            self.__set_model_headers(model, "Книги")
            self.table_view_user.setModel(model)

    def __on_date_edit_order_date_changed(self):
        if self.combo_box_user.currentText() == "Заказы":
            from_day = self.date_edit_order_from.date().day()
            from_month = self.date_edit_order_from.date().month()
            from_year = self.date_edit_order_from.date().year()
            to_day = self.date_edit_order_to.date().day()
            to_month = self.date_edit_order_to.date().month()
            to_year = self.date_edit_order_to.date().year()
            model = QSqlRelationalTableModel(None, self.database)
            model.setTable("orders_view")
            model.setJoinMode(
                QSqlRelationalTableModel.JoinMode.LeftJoin
            )
            model.setFilter(
                f"time >= '{from_day}.{from_month}.{from_year}' and "
                f"time <= '{to_day}.{to_month}.{to_year}'::date + "
                f"interval '1 day'"
            )
            model.setSort(0, Qt.SortOrder.AscendingOrder)
            model.setRelation(
                1, QSqlRelation("customers", "id", "first_name")
            )
            model.setRelation(
                2, QSqlRelation("payment_methods", "id", "name")
            )
            model.setRelation(
                3, QSqlRelation("couriers", "id", "name")
            )
            model.select()
            self.__set_model_headers(model, "Заказы")
            self.table_view_user.setModel(model)

    def __on_click_button_report_user(self):
        table_name = self.combo_box_user.currentText()
        if table_name == "Клиенты":
            index = self.table_view_user.currentIndex()
            customer_id = index.sibling(index.row(), 0).data()
            if customer_id:
                dialog = CustomerStatisticsDialog(
                    self.database, customer_id
                )
                dialog.exec()
        elif table_name == "Книги":
            index = self.table_view_user.currentIndex()
            book_id = index.sibling(index.row(), 0).data()
            if book_id:
                dialog = TableReportDialog(
                    self.database,
                    f"select * from get_book_reviews({book_id})"
                )
                dialog.exec()
        elif table_name == "Заказы":
            index = self.table_view_user.currentIndex()
            order_id = index.sibling(index.row(), 0).data()
            if order_id:
                dialog = TableReportDialog(
                    self.database,
                    f"select * from get_order_structure({order_id})"
                )
                dialog.exec()

    def __on_click_button_report_user_2(self):
        table_name = self.combo_box_user.currentText()
        if table_name == "Книги":
            dialog = TableReportDialog2(self.database, True)
            dialog.exec()
        elif table_name == "Заказы":
            dialog = TableReportDialog2(self.database, False)
            dialog.exec()

    def __set_model_headers(
            self, model: QSqlTableModel, table_name: str
    ):
        if table_name == "Клиенты":
            model.setHeaderData(
                0, Qt.Orientation.Horizontal, "Номер"
            )
            model.setHeaderData(
                1, Qt.Orientation.Horizontal, "Имя"
            )
            model.setHeaderData(
                2, Qt.Orientation.Horizontal, "Фамилия"
            )
            model.setHeaderData(
                3, Qt.Orientation.Horizontal, "Дата рождения"
            )
            model.setHeaderData(
                4, Qt.Orientation.Horizontal, "Телефон"
            )
            model.setHeaderData(
                5, Qt.Orientation.Horizontal, "Почта"
            )
        elif table_name == "Книги":
            model.setHeaderData(
                0, Qt.Orientation.Horizontal, "Номер"
            )
            model.setHeaderData(
                1, Qt.Orientation.Horizontal, "Название"
            )
            model.setHeaderData(
                2, Qt.Orientation.Horizontal, "Описание"
            )
            model.setHeaderData(
                3, Qt.Orientation.Horizontal, "Категория"
            )
            model.setHeaderData(
                4, Qt.Orientation.Horizontal, "Издательство"
            )
            model.setHeaderData(
                5, Qt.Orientation.Horizontal, "ISBN"
            )
            model.setHeaderData(
                6, Qt.Orientation.Horizontal, "Возрастной рейтинг"
            )
            model.setHeaderData(
                7, Qt.Orientation.Horizontal, "Год издания"
            )
            model.setHeaderData(
                8, Qt.Orientation.Horizontal, "Количество страниц"
            )
            model.setHeaderData(
                9, Qt.Orientation.Horizontal, "Вес"
            )
            model.setHeaderData(
                10, Qt.Orientation.Horizontal, "Цена"
            )
            model.setHeaderData(
                11, Qt.Orientation.Horizontal, "Количество на складе"
            )
        elif table_name == "Заказы":
            model.setHeaderData(
                0, Qt.Orientation.Horizontal, "Номер"
            )
            model.setHeaderData(
                1, Qt.Orientation.Horizontal, "Клиент"
            )
            model.setHeaderData(
                2, Qt.Orientation.Horizontal, "Способ оплаты"
            )
            model.setHeaderData(
                3, Qt.Orientation.Horizontal, "Курьер"
            )
            model.setHeaderData(
                4, Qt.Orientation.Horizontal, "Время заказа"
            )
            model.setHeaderData(
                5, Qt.Orientation.Horizontal, "Общая стоимость"
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main = MainWindow()
    main.show()
    sys.exit(app.exec())
