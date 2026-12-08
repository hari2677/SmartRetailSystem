
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QSpinBox,
    QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFrame,
    QAbstractItemView
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from src.product_manager import get_all_products
from src.sales_manager import (
    record_sale,
    get_sales_history,
    get_sales_summary
)


class SalesPage(QWidget):

    def __init__(self):
        super().__init__()

        self.cart = []
        self.products = []

        self.setStyleSheet("""
            QWidget {
                color: #17243A;
                font-family: Segoe UI;
            }

            QFrame#metricCard, QFrame#sectionCard {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 10px;
            }

            QLabel#metricTitle {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#metricValue {
                color: #17243A;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel#sectionTitle {
                font-size: 17px;
                font-weight: bold;
            }

            QComboBox, QSpinBox {
                background-color: white;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 8px;
                min-height: 22px;
            }

            QPushButton {
                background-color: #E2E8F0;
                color: #17243A;
                border: none;
                border-radius: 6px;
                padding: 10px 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #CBD5E1;
            }

            QPushButton#addButton {
                background-color: #2563EB;
                color: white;
            }

            QPushButton#addButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton#checkoutButton {
                background-color: #15803D;
                color: white;
            }

            QPushButton#checkoutButton:hover {
                background-color: #166534;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E5EAF1;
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

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(5, 5, 5, 5)

        # Page heading
        title = QLabel("Sales Management / POS")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        description = QLabel(
            "Process customer purchases and monitor business sales."
        )
        description.setStyleSheet("color: #64748B;")

        layout.addWidget(title)
        layout.addWidget(description)

        # Sales KPI cards
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(15)

        self.revenue_card = self.create_card("Total Revenue")
        self.profit_card = self.create_card("Gross Profit")
        self.units_card = self.create_card("Units Sold")
        self.transactions_card = self.create_card("Transactions")

        metrics_layout.addWidget(self.revenue_card)
        metrics_layout.addWidget(self.profit_card)
        metrics_layout.addWidget(self.units_card)
        metrics_layout.addWidget(self.transactions_card)

        layout.addLayout(metrics_layout)

        # Product selection
        selection_section = QFrame()
        selection_section.setObjectName("sectionCard")

        selection_layout = QVBoxLayout(selection_section)
        selection_layout.setContentsMargins(18, 15, 18, 15)

        selection_title = QLabel("Add Products to Cart")
        selection_title.setObjectName("sectionTitle")

        selection_row = QHBoxLayout()

        self.product_select = QComboBox()
        self.product_select.setMinimumHeight(40)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 100000)
        self.quantity_input.setValue(1)
        self.quantity_input.setMinimumHeight(40)

        add_button = QPushButton("Add to Cart")
        add_button.setObjectName("addButton")
        add_button.clicked.connect(self.add_to_cart)

        selection_row.addWidget(QLabel("Product:"))
        selection_row.addWidget(self.product_select, 3)
        selection_row.addWidget(QLabel("Quantity:"))
        selection_row.addWidget(self.quantity_input, 1)
        selection_row.addWidget(add_button)

        selection_layout.addWidget(selection_title)
        selection_layout.addLayout(selection_row)

        layout.addWidget(selection_section)

        # Shopping cart
        cart_section = QFrame()
        cart_section.setObjectName("sectionCard")

        cart_layout = QVBoxLayout(cart_section)
        cart_layout.setContentsMargins(18, 15, 18, 15)

        cart_header = QHBoxLayout()

        cart_title = QLabel("Shopping Cart")
        cart_title.setObjectName("sectionTitle")

        self.cart_count = QLabel("0 items")
        self.cart_count.setStyleSheet("color: #64748B;")

        cart_header.addWidget(cart_title)
        cart_header.addStretch()
        cart_header.addWidget(self.cart_count)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels([
            "Product", "Quantity", "Unit Price", "Subtotal"
        ])

        self.configure_table(self.cart_table)

        # Improved cart visibility
        self.cart_table.setMinimumHeight(180)
        self.cart_table.setSizeAdjustPolicy(
            QAbstractItemView.SizeAdjustPolicy.AdjustToContents
        )
        self.cart_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        cart_layout.addLayout(cart_header)
        cart_layout.addWidget(self.cart_table)

        # Cart actions
        actions_layout = QHBoxLayout()

        self.total_label = QLabel("Total: €0.00")
        self.total_label.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #17243A;"
        )

        remove_button = QPushButton("Remove Selected")
        remove_button.clicked.connect(self.remove_selected)

        clear_button = QPushButton("Clear Cart")
        clear_button.clicked.connect(self.clear_cart)

        checkout_button = QPushButton("Complete Sale")
        checkout_button.setObjectName("checkoutButton")
        checkout_button.clicked.connect(self.complete_sale)

        actions_layout.addWidget(self.total_label)
        actions_layout.addStretch()
        actions_layout.addWidget(remove_button)
        actions_layout.addWidget(clear_button)
        actions_layout.addWidget(checkout_button)

        cart_layout.addLayout(actions_layout)

        layout.addWidget(cart_section)

        # Transaction history
        history_section = QFrame()
        history_section.setObjectName("sectionCard")

        history_layout = QVBoxLayout(history_section)
        history_layout.setContentsMargins(18, 15, 18, 15)

        history_header = QHBoxLayout()

        history_title = QLabel("Sales Transaction History")
        history_title.setObjectName("sectionTitle")

        history_button = QPushButton("Refresh History")
        history_button.clicked.connect(self.refresh_all)

        history_header.addWidget(history_title)
        history_header.addStretch()
        history_header.addWidget(history_button)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(9)

        self.history_table.setHorizontalHeaderLabels([
            "Sale ID",
            "Transaction ID",
            "Product",
            "Quantity",
            "Unit Price",
            "Unit Cost",
            "Revenue",
            "Gross Profit",
            "Sale Date"
        ])

        self.configure_table(self.history_table)
        self.history_table.setMinimumHeight(230)

        history_layout.addLayout(history_header)
        history_layout.addWidget(self.history_table)

        layout.addWidget(history_section)
        layout.addStretch()

        self.refresh_all()

    # Create KPI card
    def create_card(self, title):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(85)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 12, 15, 12)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel("0")
        value_label.setObjectName("metricValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        card.value_label = value_label

        return card

    # Configure tables
    def configure_table(self, table):

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)

    # Load available products
    def load_products(self):

        self.products = [
            p for p in get_all_products()
            if p[5] > 0
        ]

        self.product_select.clear()

        for product in self.products:
            self.product_select.addItem(
                f"{product[1]} | Stock: {product[5]} "
                f"| €{product[4]:.2f}",
                product[0]
            )

    # Add product to cart
    def add_to_cart(self):

        product_id = self.product_select.currentData()

        if product_id is None:
            QMessageBox.warning(
                self,
                "No Products",
                "No products are currently available."
            )
            return

        product = next(
            (p for p in self.products if p[0] == product_id),
            None
        )

        if product is None:
            return

        quantity = self.quantity_input.value()

        existing_item = next(
            (
                item for item in self.cart
                if item["product_id"] == product_id
            ),
            None
        )

        existing_quantity = (
            existing_item["quantity"] if existing_item else 0
        )

        if existing_quantity + quantity > product[5]:
            QMessageBox.warning(
                self,
                "Insufficient Stock",
                f"Available stock for {product[1]}: {product[5]}"
            )
            return

        if existing_item:
            existing_item["quantity"] += quantity
        else:
            self.cart.append({
                "product_id": product[0],
                "product_name": product[1],
                "quantity": quantity,
                "unit_price": product[4]
            })

        self.refresh_cart()

    # Refresh shopping cart
    def refresh_cart(self):

        self.cart_table.setRowCount(len(self.cart))

        total = 0
        total_items = 0

        for row, item in enumerate(self.cart):

            subtotal = item["quantity"] * item["unit_price"]
            total += subtotal
            total_items += item["quantity"]

            values = [
                item["product_name"],
                str(item["quantity"]),
                f"€{item['unit_price']:.2f}",
                f"€{subtotal:.2f}"
            ]

            for column, value in enumerate(values):

                cell = QTableWidgetItem(value)
                cell.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.cart_table.setItem(row, column, cell)

        self.total_label.setText(f"Total: €{total:.2f}")
        self.cart_count.setText(f"{total_items} items")

        self.cart_table.resizeRowsToContents()

    # Remove selected cart item
    def remove_selected(self):

        row = self.cart_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a cart item."
            )
            return

        self.cart.pop(row)
        self.refresh_cart()

    # Clear shopping cart
    def clear_cart(self):

        if not self.cart:
            return

        confirmation = QMessageBox.question(
            self,
            "Clear Cart",
            "Remove all products from the shopping cart?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:
            self.cart = []
            self.refresh_cart()

    # Complete sale
    def complete_sale(self):

        if not self.cart:
            QMessageBox.warning(
                self,
                "Empty Cart",
                "Please add products before completing a sale."
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Confirm Sale",
            f"Complete sale for {self.total_label.text()}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            transaction_id = record_sale(self.cart)

            QMessageBox.information(
                self,
                "Sale Successful",
                f"Transaction completed!\n\n"
                f"Transaction ID: {transaction_id}"
            )

            self.cart = []
            self.refresh_all()

        except (ValueError, KeyError) as error:

            QMessageBox.warning(
                self,
                "Transaction Error",
                str(error)
            )

            self.load_products()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

            self.load_products()

    # Refresh KPI cards
    def refresh_summary(self):

        revenue, cost, units, profit = get_sales_summary()
        history = get_sales_history()

        self.revenue_card.value_label.setText(
            f"€{revenue:.2f}"
        )

        self.profit_card.value_label.setText(
            f"€{profit:.2f}"
        )

        self.units_card.value_label.setText(
            str(int(units))
        )

        transaction_count = len(
            set(sale[1] for sale in history)
        )

        self.transactions_card.value_label.setText(
            str(transaction_count)
        )

    # Refresh transaction history
    def refresh_history(self):

        history = get_sales_history()

        self.history_table.setRowCount(len(history))

        for row, sale in enumerate(history):

            for column, value in enumerate(sale):

                if column in (4, 5, 6, 7):
                    display_value = f"€{float(value):.2f}"
                else:
                    display_value = str(value)

                item = QTableWidgetItem(display_value)

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if column == 7:
                    item.setForeground(
                        QColor("#15803D")
                    )

                self.history_table.setItem(
                    row, column, item
                )

        self.history_table.scrollToBottom()

    # Refresh entire sales page
    def refresh_all(self):

        self.load_products()
        self.refresh_cart()
        self.refresh_summary()
        self.refresh_history()
