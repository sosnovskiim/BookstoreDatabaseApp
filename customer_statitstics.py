from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_customer_statistics import (
    Ui_dialog_customer_statistics
)


class CustomerStatisticsDialog(
    QDialog, Ui_dialog_customer_statistics
):
    database: QSqlDatabase
    customer_id: int

    def __init__(self, database: QSqlDatabase, customer_id: int):
        super().__init__()
        self.setupUi(self)
        self.database = database
        self.customer_id = customer_id
        self.__fill_statistics_labels()

    def __fill_statistics_labels(self):
        query = QSqlQuery(self.database)
        query.exec(
            f"select * from get_customer_statistics({self.customer_id})"
        )
        if query.next():
            self.label_orders_made.setText(str(query.value(0)))
            self.label_books_purchased.setText(str(query.value(1)))
            self.label_money_spent.setText(str(query.value(2)))
            self.label_reviews_made.setText(str(query.value(3)))
