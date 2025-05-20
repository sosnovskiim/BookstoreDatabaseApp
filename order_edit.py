from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_order_edit import Ui_dialog_order_edit


class OrderEditDialog(QDialog, Ui_dialog_order_edit):
    query: QSqlQuery
    order_params: list
    couriers: dict[str, int] = dict()

    def __init__(self, database: QSqlDatabase, order_params: list):
        super().__init__()
        self.setupUi(self)
        self.query = QSqlQuery(database)
        self.order_params = order_params
        self.__prepare_combo_boxes()
        self.button_save.clicked.connect(
            self.__on_click_button_save
        )

    def __prepare_combo_boxes(self):
        self.combo_box_customer.addItem(self.order_params[1])
        self.combo_box_payment_method.addItem(self.order_params[2])
        self.query.exec("select id, name from couriers")
        self.combo_box_courier.addItem("Самовывоз")
        while self.query.next():
            id, name = self.query.value(0), self.query.value(1)
            courier = f"{id} - {name}"
            self.combo_box_courier.addItem(courier)
            self.couriers[courier] = id
            if name == self.order_params[3]:
                self.combo_box_courier.setCurrentText(courier)

    def __on_click_button_save(self):
        if self.combo_box_courier.currentText() != "Самовывоз":
            courier_id = self.couriers[
                self.combo_box_courier.currentText()
            ]
            self.query.exec(
                f"update orders_view set courier_id = {courier_id} "
                f"where id = {self.order_params[0]}"
            )
        else:
            self.query.exec(
                f"update orders_view set courier_id = null "
                f"where id = {self.order_params[0]}"
            )
        super().accept()
