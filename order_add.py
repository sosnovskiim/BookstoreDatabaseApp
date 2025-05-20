from PyQt6.QtCore import QTime, QDate
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_order_add import Ui_dialog_order_add


class OrderAddDialog(QDialog, Ui_dialog_order_add):
    query: QSqlQuery
    customers: dict[str, int] = dict()
    payment_methods: dict[str, int] = dict()
    couriers: dict[str, int] = dict()

    def __init__(self, database: QSqlDatabase):
        super().__init__()
        self.setupUi(self)
        self.query = QSqlQuery(database)
        self.__prepare_combo_boxes()
        self.time_edit.setTime(QTime.currentTime())
        self.calendar_widget.setMaximumDate(QDate.currentDate())
        self.label_error.setVisible(False)
        self.button_save.clicked.connect(
            self.__on_click_button_save
        )

    def __prepare_combo_boxes(self):
        self.query.exec("select id, first_name from customers")
        self.combo_box_customer.addItem("Не выбран")
        while self.query.next():
            id, name = self.query.value(0), self.query.value(1)
            customer = f"{id} - {name}"
            self.combo_box_customer.addItem(customer)
            self.customers[customer] = id
        self.query.exec("select id, name from payment_methods")
        self.combo_box_payment_method.addItem("Не выбран")
        while self.query.next():
            id, name = self.query.value(0), self.query.value(1)
            payment_method = f"{id} - {name}"
            self.combo_box_payment_method.addItem(payment_method)
            self.payment_methods[payment_method] = id
        self.query.exec("select id, name from couriers")
        self.combo_box_courier.addItem("Самовывоз")
        while self.query.next():
            id, name = self.query.value(0), self.query.value(1)
            courier = f"{id} - {name}"
            self.combo_box_courier.addItem(courier)
            self.couriers[courier] = id

    def __on_click_button_save(self):
        if self.combo_box_customer.currentText() == "Не выбран":
            self.__show_error("Ошибка: клиент не выбран")
            return
        elif self.combo_box_payment_method.currentText() == "Не выбран":
            self.__show_error("Ошибка: способ оплаты не выбран")
            return
        customer_id = self.customers[
            self.combo_box_customer.currentText()
        ]
        payment_method_id = self.payment_methods[
            self.combo_box_payment_method.currentText()
        ]
        time = (f"'{self.calendar_widget.selectedDate().year()}-"
                f"{self.calendar_widget.selectedDate().month()}-"
                f"{self.calendar_widget.selectedDate().day()} "
                f"{self.time_edit.time().hour()}:"
                f"{self.time_edit.time().minute()}'")
        if self.combo_box_courier.currentText() != "Самовывоз":
            courier_id = self.couriers[
                self.combo_box_courier.currentText()
            ]
            self.query.exec(
                "insert into orders_view"
                "(customer_id, payment_method_id, courier_id, time)"
                f"values ({customer_id}, {payment_method_id}, {courier_id}, {time})"
            )
        else:
            self.query.exec(
                "insert into orders_view"
                "(customer_id, payment_method_id, time)"
                f"values ({customer_id}, {payment_method_id}, {time})"
            )
        super().accept()

    def __show_error(self, text: str):
        self.label_error.setText(text)
        self.label_error.setVisible(True)
