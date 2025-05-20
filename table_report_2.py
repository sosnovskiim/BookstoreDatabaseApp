from PyQt6.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_table_report_2 import Ui_dialog_table_report_2


class TableReportDialog2(QDialog, Ui_dialog_table_report_2):
    database: QSqlDatabase
    query_report: str
    is_books: bool

    def __init__(
            self, database: QSqlDatabase, is_books: bool
    ):
        super().__init__()
        self.setupUi(self)
        self.database = database
        self.is_books = is_books
        if is_books:
            # self.label.setVisible(False)
            # self.label_2.setVisible(False)
            # self.date_edit_from.setVisible(False)
            # self.date_edit_to.setVisible(False)
            # self.table_view_report.move(10, 10)
            # self.table_view_report.resize(300, 220)
            self.label_3.setVisible(False)
            self.label_4.setVisible(False)
        else:
            self.table_view_report.setVisible(False)
        query = QSqlQuery(self.database)
        min_date_time, max_date_time = None, None
        query.exec("select min(time) from orders")
        if query.next():
            min_date_time = query.value(0)
        query.exec("select max(time) from orders")
        if query.next():
            max_date_time = query.value(0)
        min_date = min_date_time.date()
        max_date = max_date_time.date()
        self.date_edit_from.setMinimumDate(min_date)
        self.date_edit_from.setMaximumDate(max_date)
        self.date_edit_to.setMinimumDate(min_date)
        self.date_edit_to.setMaximumDate(max_date)
        self.date_edit_to.setDate(max_date)
        self.date_edit_from.dateChanged.connect(
            self.__on_date_edit_order_date_changed
        )
        self.date_edit_to.dateChanged.connect(
            self.__on_date_edit_order_date_changed
        )
        self.__fill_table_view()

    def __fill_table_view(self):
        query = QSqlQuery(self.database)
        if self.is_books:
            from_day = self.date_edit_from.date().day()
            from_month = self.date_edit_from.date().month()
            from_year = self.date_edit_from.date().year()
            to_day = self.date_edit_to.date().day()
            to_month = self.date_edit_to.date().month()
            to_year = self.date_edit_to.date().year()
            query.exec(
                "select b.name, sum(bo.quantity * b.price) as total_revenue "
                "from books_orders bo join books b on bo.book_id = b.id "
                "left join orders o on bo.order_id = o.id where "
                f"time >= '{from_day}.{from_month}.{from_year}' and "
                f"time <= '{to_day}.{to_month}.{to_year}'::date + "
                f"interval '1 day' "
                f"group by b.name order by total_revenue desc"
            )
            model = QSqlTableModel(None, self.database)
            model.setQuery(query)
            model.select()
            self.table_view_report.setModel(model)
        else:
            from_day = self.date_edit_from.date().day()
            from_month = self.date_edit_from.date().month()
            from_year = self.date_edit_from.date().year()
            to_day = self.date_edit_to.date().day()
            to_month = self.date_edit_to.date().month()
            to_year = self.date_edit_to.date().year()
            query.exec(
                "select sum(total_cost) from orders where "
                f"time >= '{from_day}.{from_month}.{from_year}' and "
                f"time <= '{to_day}.{to_month}.{to_year}'::date + "
                f"interval '1 day'"
            )
            query.next()
            self.label_4.setText(str(query.value(0)))

    def __on_date_edit_order_date_changed(self):
        if self.is_books:
            from_day = self.date_edit_from.date().day()
            from_month = self.date_edit_from.date().month()
            from_year = self.date_edit_from.date().year()
            to_day = self.date_edit_to.date().day()
            to_month = self.date_edit_to.date().month()
            to_year = self.date_edit_to.date().year()
            query = QSqlQuery(self.database)
            query.exec(
                "select b.name, sum(bo.quantity * b.price) as total_revenue "
                "from books_orders bo join books b on bo.book_id = b.id "
                "left join orders o on bo.order_id = o.id where "
                f"time >= '{from_day}.{from_month}.{from_year}' and "
                f"time <= '{to_day}.{to_month}.{to_year}'::date + "
                f"interval '1 day' "
                f"group by b.name order by total_revenue desc"
            )
            model = QSqlTableModel(None, self.database)
            model.setQuery(query)
            model.select()
            self.table_view_report.setModel(model)
        else:
            from_day = self.date_edit_from.date().day()
            from_month = self.date_edit_from.date().month()
            from_year = self.date_edit_from.date().year()
            to_day = self.date_edit_to.date().day()
            to_month = self.date_edit_to.date().month()
            to_year = self.date_edit_to.date().year()
            query = QSqlQuery(self.database)
            query.exec(
                "select sum(total_cost) from orders where "
                f"time >= '{from_day}.{from_month}.{from_year}' and "
                f"time <= '{to_day}.{to_month}.{to_year}'::date + "
                f"interval '1 day'"
            )
            query.next()
            self.label_4.setText(str(query.value(0)))

# "select b.name, sum(bo.quantity * b.price) as total_revenue "
#                 "from books_orders bo join books b on bo.book_id = b.id "
#                 "group by b.name order by total_revenue desc"