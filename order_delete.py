from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_order_delete import Ui_dialog_order_delete


class OrderDeleteDialog(QDialog, Ui_dialog_order_delete):
    query: QSqlQuery
    order_id: int

    def __init__(self, database: QSqlDatabase, order_id: int):
        super().__init__()
        self.setupUi(self)
        self.query = QSqlQuery(database)
        self.order_id = order_id
        self.label_message.setText(
            f"Вы действительно хотите удалить заказ под номером {order_id}?"
        )
        self.button_delete.clicked.connect(
            self.__on_click_button_delete
        )

    def __on_click_button_delete(self):
        self.query.exec(
            f"delete from orders_view where id = {self.order_id}"
        )
        super().accept()
