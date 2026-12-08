
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView
)

from PySide6.QtCore import Qt

from src.sales_manager import get_sales_summary, get_sales_history
from src.product_manager import get_all_products


class Dashboard(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                color: #17243A;
                font-family: Segoe UI;
            }

            QFrame#metricCard {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLabel#metricTitle {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#metricValue {
                color: #17243A;
                font-size: 25px;
                font-weight: bold;
            }

            QFrame#sectionCard {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                font-size: 17px;
                font-weight: bold;
                color: #17243A;
            }

            QPushButton#refreshButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 16px;
                font-weight: bold;
            }

            QPushButton#refreshButton:hover {
                background-color: #1D4ED8;
            }

            QTableWidget {
                background-color: white;
                border: none;
                gridline-color: #E5EAF1;
                font-size: 12px;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #475569;
                padding: 9px;
                border: none;
                font-weight: bold;
            }
        """)

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(18)
        self.layout.setContentsMargins(5, 5, 5, 5)

        self.build_dashboard()
        self.refresh_dashboard()

    def build_dashboard(self):

        # Header
        header = QHBoxLayout()

        title = QLabel("Business Overview")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        refresh_button = QPushButton("Refresh Dashboard")
        refresh_button.setObjectName("refreshButton")
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.clicked.connect(self.refresh_dashboard)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(refresh_button)

        self.layout.addLayout(header)

        # KPI cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        self.products_card = self.create_card("Total Products")
        self.revenue_card = self.create_card("Total Revenue")
        self.profit_card = self.create_card("Gross Profit")
        self.stock_card = self.create_card("Low Stock Items")

        cards_layout.addWidget(self.products_card)
        cards_layout.addWidget(self.revenue_card)
        cards_layout.addWidget(self.profit_card)
        cards_layout.addWidget(self.stock_card)

        self.layout.addLayout(cards_layout)

        # Sales performance section
        sales_section = QFrame()
        sales_section.setObjectName("sectionCard")

        sales_layout = QVBoxLayout(sales_section)
        sales_layout.setContentsMargins(20, 18, 20, 18)

        sales_title = QLabel("Sales Performance")
        sales_title.setObjectName("sectionTitle")

        self.sales_info = QLabel()
        self.sales_info.setStyleSheet(
            "font-size: 14px; color: #475569; padding: 8px;"
        )

        sales_layout.addWidget(sales_title)
        sales_layout.addWidget(self.sales_info)

        self.layout.addWidget(sales_section)

        # Recent sales section
        recent_section = QFrame()
        recent_section.setObjectName("sectionCard")

        recent_layout = QVBoxLayout(recent_section)
        recent_layout.setContentsMargins(20, 18, 20, 18)

        recent_title = QLabel("Recent Sales Transactions")
        recent_title.setObjectName("sectionTitle")

        self.recent_table = QTableWidget()
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels([
            "Transaction ID",
            "Product",
            "Quantity",
            "Revenue",
            "Date"
        ])

        self.recent_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.recent_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.recent_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.recent_table.setMaximumHeight(230)

        recent_layout.addWidget(recent_title)
        recent_layout.addWidget(self.recent_table)

        self.layout.addWidget(recent_section)

        # Inventory alerts
        inventory_section = QFrame()
        inventory_section.setObjectName("sectionCard")

        inventory_layout = QVBoxLayout(inventory_section)
        inventory_layout.setContentsMargins(20, 18, 20, 18)

        inventory_title = QLabel("Inventory Alerts")
        inventory_title.setObjectName("sectionTitle")

        self.inventory_info = QLabel()
        self.inventory_info.setWordWrap(True)
        self.inventory_info.setStyleSheet(
            "font-size: 13px; padding: 8px;"
        )

        inventory_layout.addWidget(inventory_title)
        inventory_layout.addWidget(self.inventory_info)

        self.layout.addWidget(inventory_section)

        self.layout.addStretch()

    def create_card(self, title):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(105)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 15, 16, 15)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel("0")
        value_label.setObjectName("metricValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        card.value_label = value_label

        return card

    def refresh_dashboard(self):

        # Read current database information
        products = get_all_products()
        revenue, cost, units, profit = get_sales_summary()

        # Identify low-stock products
        low_stock = [
            product for product in products
            if product[5] <= product[6]
        ]

        # Update KPI cards
        self.products_card.value_label.setText(str(len(products)))

        self.revenue_card.value_label.setText(
            f"€{revenue:.2f}"
        )

        self.profit_card.value_label.setText(
            f"€{profit:.2f}"
        )

        self.stock_card.value_label.setText(
            str(len(low_stock))
        )

        # Update sales performance
        self.sales_info.setText(
            f"Total Units Sold: {int(units)}        "
            f"Total Cost: €{cost:.2f}        "
            f"Gross Profit: €{profit:.2f}"
        )

        # Update recent transactions
        sales = get_sales_history()

        self.recent_table.setRowCount(0)

        # Show the latest five sales records
        for sale in reversed(sales[-5:]):

            row = self.recent_table.rowCount()
            self.recent_table.insertRow(row)

            values = [
                str(sale[1]),
                str(sale[2]),
                str(sale[3]),
                f"€{float(sale[6]):.2f}",
                str(sale[8])
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.recent_table.setItem(row, column, item)

        # Update inventory alerts
        if low_stock:

            alert_text = "\n".join(
                f"⚠  {product[1]} — Stock: {product[5]} "
                f"| Reorder level: {product[6]}"
                for product in low_stock
            )

            self.inventory_info.setStyleSheet(
                "color: #B45309; font-size: 13px; padding: 8px;"
            )

            self.inventory_info.setText(alert_text)

        else:

            self.inventory_info.setStyleSheet(
                "color: #15803D; font-size: 13px; padding: 8px;"
            )

            self.inventory_info.setText(
                "All products have sufficient stock."
            )
