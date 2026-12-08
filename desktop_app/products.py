
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView,
    QDialog, QFormLayout, QComboBox,
    QDoubleSpinBox, QSpinBox, QDialogButtonBox,
    QFrame
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from src.product_manager import (
    get_all_products,
    add_product,
    update_product,
    delete_product
)


class ProductsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.all_products = []

        self.setStyleSheet("""
            QWidget {
                color: #17243A;
                font-family: Segoe UI;
            }

            QFrame#summaryCard {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 10px;
            }

            QLabel#summaryTitle {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#summaryValue {
                font-size: 23px;
                font-weight: bold;
                color: #17243A;
            }

            QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox {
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

            QPushButton#deleteButton {
                background-color: #FEE2E2;
                color: #B91C1C;
            }

            QPushButton#deleteButton:hover {
                background-color: #FECACA;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E5EAF1;
                border-radius: 8px;
                gridline-color: #E5EAF1;
                font-size: 12px;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #475569;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(5, 5, 5, 5)

        # Page heading
        title = QLabel("Product Management")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        description = QLabel(
            "Manage products, prices and retail inventory."
        )
        description.setStyleSheet("color: #64748B;")

        layout.addWidget(title)
        layout.addWidget(description)

        # Summary cards
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(15)

        self.total_card = self.create_summary_card(
            "Total Products"
        )

        self.low_stock_card = self.create_summary_card(
            "Low Stock Products"
        )

        summary_layout.addWidget(self.total_card)
        summary_layout.addWidget(self.low_stock_card)

        layout.addLayout(summary_layout)

        # Search and category filter
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search products by name..."
        )
        self.search_input.setMinimumHeight(38)
        self.search_input.textChanged.connect(
            self.apply_filters
        )

        self.category_filter = QComboBox()
        self.category_filter.addItems([
            "All Categories",
            "Dairy",
            "Bakery",
            "Grocery",
            "Fruits",
            "Beverages",
            "Snacks",
            "Household",
            "Other"
        ])
        self.category_filter.setMinimumHeight(38)
        self.category_filter.currentTextChanged.connect(
            self.apply_filters
        )

        filter_layout.addWidget(self.search_input, 2)
        filter_layout.addWidget(self.category_filter, 1)

        layout.addLayout(filter_layout)

        # Action buttons
        action_layout = QHBoxLayout()

        add_button = QPushButton("+ Add Product")
        add_button.setObjectName("addButton")
        add_button.clicked.connect(self.open_add_product)

        edit_button = QPushButton("Edit Selected")
        edit_button.clicked.connect(self.open_edit_product)

        delete_button = QPushButton("Delete Selected")
        delete_button.setObjectName("deleteButton")
        delete_button.clicked.connect(
            self.delete_selected_product
        )

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_products)

        action_layout.addWidget(add_button)
        action_layout.addWidget(edit_button)
        action_layout.addWidget(delete_button)
        action_layout.addStretch()
        action_layout.addWidget(refresh_button)

        layout.addLayout(action_layout)

        # Inventory table
        self.table = QTableWidget()
        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Product Name",
            "Category",
            "Purchase Price",
            "Selling Price",
            "Stock",
            "Reorder Level",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(False)
        self.table.verticalHeader().setVisible(False)

        layout.addWidget(self.table)

        self.load_products()

    # Create summary card
    def create_summary_card(self, title):

        card = QFrame()
        card.setObjectName("summaryCard")
        card.setMinimumHeight(85)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 12)

        title_label = QLabel(title)
        title_label.setObjectName("summaryTitle")

        value_label = QLabel("0")
        value_label.setObjectName("summaryValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        card.value_label = value_label

        return card

    # Load all products
    def load_products(self):

        self.all_products = get_all_products()

        self.apply_filters()

    # Apply search and category filters
    def apply_filters(self):

        keyword = self.search_input.text().strip().lower()
        selected_category = self.category_filter.currentText()

        filtered_products = []

        for product in self.all_products:

            product_name = str(product[1]).lower()
            product_category = str(product[2])

            matches_name = keyword in product_name

            matches_category = (
                selected_category == "All Categories"
                or product_category == selected_category
            )

            if matches_name and matches_category:
                filtered_products.append(product)

        self.display_products(filtered_products)

        # Update summary cards using all products
        low_stock = [
            product for product in self.all_products
            if product[5] <= product[6]
        ]

        self.total_card.value_label.setText(
            str(len(self.all_products))
        )

        self.low_stock_card.value_label.setText(
            str(len(low_stock))
        )

    # Display products
    def display_products(self, products):

        self.table.setRowCount(len(products))

        for row, product in enumerate(products):

            low_stock = product[5] <= product[6]

            values = [
                str(product[0]),
                str(product[1]),
                str(product[2]),
                f"€{float(product[3]):.2f}",
                f"€{float(product[4]):.2f}",
                str(product[5]),
                str(product[6]),
                "Low Stock" if low_stock else "In Stock"
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if low_stock and column in (5, 7):
                    item.setForeground(
                        QColor("#B45309")
                    )
                    item.setBackground(
                        QColor("#FEF3C7")
                    )

                elif column == 7:
                    item.setForeground(
                        QColor("#15803D")
                    )

                self.table.setItem(row, column, item)

        self.table.resizeRowsToContents()

    # Create product form
    def create_product_form(self, product=None):

        dialog = QDialog(self)

        if product:
            dialog.setWindowTitle("Edit Product")
        else:
            dialog.setWindowTitle("Add New Product")

        dialog.setMinimumWidth(420)

        dialog.setStyleSheet("""
            QDialog {
                background-color: #F8FAFC;
            }

            QLabel {
                color: #17243A;
            }

            QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox {
                background-color: white;
                padding: 8px;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
            }
        """)

        form = QFormLayout(dialog)
        form.setSpacing(12)

        name = QLineEdit(
            product[1] if product else ""
        )

        category = QComboBox()
        category.addItems([
            "Dairy", "Bakery", "Grocery", "Fruits",
            "Beverages", "Snacks", "Household", "Other"
        ])

        if product:
            index = category.findText(product[2])
            if index >= 0:
                category.setCurrentIndex(index)

        purchase = QDoubleSpinBox()
        purchase.setRange(0.01, 100000)
        purchase.setDecimals(2)
        purchase.setPrefix("€ ")
        purchase.setValue(
            float(product[3]) if product else 1.00
        )

        selling = QDoubleSpinBox()
        selling.setRange(0.01, 100000)
        selling.setDecimals(2)
        selling.setPrefix("€ ")
        selling.setValue(
            float(product[4]) if product else 1.50
        )

        stock = QSpinBox()
        stock.setRange(0, 1000000)
        stock.setValue(
            int(product[5]) if product else 10
        )

        reorder = QSpinBox()
        reorder.setRange(0, 1000000)
        reorder.setValue(
            int(product[6]) if product else 5
        )

        form.addRow("Product Name:", name)
        form.addRow("Category:", category)
        form.addRow("Purchase Price:", purchase)
        form.addRow("Selling Price:", selling)
        form.addRow("Available Stock:", stock)
        form.addRow("Reorder Level:", reorder)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        form.addRow(buttons)

        return (
            dialog, name, category,
            purchase, selling, stock, reorder
        )

    # Validate product form
    def validate_product_form(self, name, purchase, selling):

        if not name.text().strip():
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please enter a product name."
            )
            return False

        if selling.value() < purchase.value():
            QMessageBox.warning(
                self,
                "Validation Error",
                "Selling price cannot be lower than purchase price."
            )
            return False

        return True

    # Add product
    def open_add_product(self):

        dialog, name, category, purchase, selling, stock, reorder = (
            self.create_product_form()
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            if not self.validate_product_form(
                name, purchase, selling
            ):
                return

            try:
                add_product(
                    name.text().strip(),
                    category.currentText(),
                    purchase.value(),
                    selling.value(),
                    stock.value(),
                    reorder.value()
                )

                QMessageBox.information(
                    self,
                    "Success",
                    "Product added successfully!"
                )

                self.load_products()

            except Exception as error:
                QMessageBox.critical(
                    self, "Error", str(error)
                )

    # Edit product
    def open_edit_product(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Product Selected",
                "Please select a product from the table."
            )
            return

        product_id = int(
            self.table.item(selected_row, 0).text()
        )

        product = next(
            (
                p for p in self.all_products
                if p[0] == product_id
            ),
            None
        )

        if product is None:
            QMessageBox.warning(
                self,
                "Not Found",
                "The selected product no longer exists."
            )
            self.load_products()
            return

        dialog, name, category, purchase, selling, stock, reorder = (
            self.create_product_form(product)
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            if not self.validate_product_form(
                name, purchase, selling
            ):
                return

            try:
                update_product(
                    product_id,
                    name.text().strip(),
                    category.currentText(),
                    purchase.value(),
                    selling.value(),
                    stock.value(),
                    reorder.value()
                )

                QMessageBox.information(
                    self,
                    "Success",
                    "Product updated successfully!"
                )

                self.load_products()

            except Exception as error:
                QMessageBox.critical(
                    self, "Error", str(error)
                )

    # Delete product safely
    def delete_selected_product(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Product Selected",
                "Please select a product to delete."
            )
            return

        product_id = int(
            self.table.item(selected_row, 0).text()
        )

        product_name = self.table.item(
            selected_row, 1
        ).text()

        confirmation = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete {product_name}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            delete_product(product_id)

            QMessageBox.information(
                self,
                "Success",
                "Product deleted successfully!"
            )

            self.load_products()

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Cannot Delete Product",
                str(error)
            )

        except Exception as error:
            QMessageBox.critical(
                self, "Error", str(error)
            )
