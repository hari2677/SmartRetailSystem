
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QTableWidget,
    QTableWidgetItem, QHeaderView,
    QPushButton, QAbstractItemView,
    QSizePolicy
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas
)

from matplotlib.figure import Figure

from src.analytics import (
    get_daily_sales,
    get_top_products,
    get_category_performance,
    get_inventory_alerts
)

from src.sales_manager import get_sales_summary
from src.product_manager import get_all_products


class AnalyticsPage(QWidget):

    def __init__(self):
        super().__init__()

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
                font-size: 12px;
            }

            QLabel#metricValue {
                color: #17243A;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel#sectionTitle {
                color: #17243A;
                font-size: 16px;
                font-weight: bold;
            }

            QPushButton#refreshButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 9px 16px;
                font-weight: bold;
            }

            QPushButton#refreshButton:hover {
                background-color: #1D4ED8;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: none;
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

        self.build_interface()
        self.refresh_analytics()

    # ------------------------------------------------
    # Main interface
    # ------------------------------------------------

    def build_interface(self):

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setSpacing(15)
        self.main_layout.setContentsMargins(5, 5, 5, 5)

        # Heading and refresh button
        header = QHBoxLayout()

        heading = QVBoxLayout()

        title = QLabel("Performance Overview")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Monitor revenue, profitability and inventory."
        )
        subtitle.setStyleSheet("color: #64748B;")

        heading.addWidget(title)
        heading.addWidget(subtitle)

        refresh_button = QPushButton("Refresh Analytics")
        refresh_button.setObjectName("refreshButton")
        refresh_button.clicked.connect(self.refresh_analytics)

        header.addLayout(heading)
        header.addStretch()
        header.addWidget(refresh_button)

        self.main_layout.addLayout(header)

        # KPI cards
        metrics = QHBoxLayout()
        metrics.setSpacing(12)

        self.products_card = self.create_card("Total Products")
        self.revenue_card = self.create_card("Total Revenue")
        self.profit_card = self.create_card("Gross Profit")
        self.stock_card = self.create_card("Low Stock Items")

        metrics.addWidget(self.products_card)
        metrics.addWidget(self.revenue_card)
        metrics.addWidget(self.profit_card)
        metrics.addWidget(self.stock_card)

        self.main_layout.addLayout(metrics)

        # Daily sales chart
        daily_section, daily_layout = self.create_section(
            "Daily Sales Performance"
        )

        self.daily_figure = Figure(
            figsize=(10, 3.2),
            dpi=100,
            facecolor="white"
        )

        self.daily_canvas = FigureCanvas(self.daily_figure)
        self.daily_canvas.setMinimumHeight(290)
        self.daily_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.daily_ax = self.daily_figure.add_subplot(111)

        daily_layout.addWidget(self.daily_canvas)

        self.main_layout.addWidget(daily_section)

        # Product and category charts
        charts = QHBoxLayout()
        charts.setSpacing(15)

        # Best-selling products
        top_section, top_layout = self.create_section(
            "Best-Selling Products"
        )

        self.top_figure = Figure(
            figsize=(5, 3.4),
            dpi=100,
            facecolor="white"
        )

        self.top_canvas = FigureCanvas(self.top_figure)
        self.top_canvas.setMinimumHeight(280)
        self.top_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.top_ax = self.top_figure.add_subplot(111)

        top_layout.addWidget(self.top_canvas)

        # Category chart
        category_section, category_layout = self.create_section(
            "Revenue by Category"
        )

        self.category_figure = Figure(
            figsize=(5, 3.4),
            dpi=100,
            facecolor="white"
        )

        self.category_canvas = FigureCanvas(
            self.category_figure
        )

        self.category_canvas.setMinimumHeight(280)
        self.category_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.category_ax = self.category_figure.add_subplot(111)

        category_layout.addWidget(self.category_canvas)

        charts.addWidget(top_section, 1)
        charts.addWidget(category_section, 1)

        self.main_layout.addLayout(charts)

        # Inventory alerts
        inventory_section, inventory_layout = self.create_section(
            "Inventory Reorder Alerts"
        )

        self.alert_table = QTableWidget()
        self.alert_table.setColumnCount(4)

        self.alert_table.setHorizontalHeaderLabels([
            "Product",
            "Category",
            "Current Stock",
            "Reorder Level"
        ])

        self.alert_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.alert_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.alert_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.alert_table.setAlternatingRowColors(True)
        self.alert_table.verticalHeader().setVisible(False)
        self.alert_table.setMinimumHeight(130)

        inventory_layout.addWidget(self.alert_table)

        self.main_layout.addWidget(inventory_section)
        self.main_layout.addStretch()

    # ------------------------------------------------
    # Reusable UI components
    # ------------------------------------------------

    def create_card(self, title):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(85)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 12, 15, 12)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel("0")
        value_label.setObjectName("metricValue")

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        card.value_label = value_label

        return card

    def create_section(self, title):

        section = QFrame()
        section.setObjectName("sectionCard")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(10)

        heading = QLabel(title)
        heading.setObjectName("sectionTitle")

        layout.addWidget(heading)

        return section, layout

    # ------------------------------------------------
    # KPI metrics
    # ------------------------------------------------

    def update_metrics(self):

        revenue, cost, units, profit = get_sales_summary()

        products = get_all_products()
        alerts = get_inventory_alerts()

        self.products_card.value_label.setText(
            str(len(products))
        )

        self.revenue_card.value_label.setText(
            f"€{revenue:.2f}"
        )

        self.profit_card.value_label.setText(
            f"€{profit:.2f}"
        )

        self.stock_card.value_label.setText(
            str(len(alerts))
        )

    # ------------------------------------------------
    # Daily revenue chart
    # ------------------------------------------------

    def update_daily_chart(self):

        data = get_daily_sales()

        self.daily_ax.clear()

        if not data.empty:

            # The shared backend returns the column named "date".
            self.daily_ax.plot(
                data["date"],
                data["revenue"],
                marker="o",
                linewidth=2.5,
                markersize=6,
                label="Revenue"
            )

            self.daily_ax.plot(
                data["date"],
                data["profit"],
                marker="o",
                linewidth=2.5,
                markersize=6,
                label="Gross Profit"
            )

            self.daily_ax.set_ylabel("Amount (€)")
            self.daily_ax.set_xlabel("Date")

            self.daily_ax.legend(
                loc="upper left",
                frameon=False
            )

            self.daily_ax.grid(
                axis="y",
                alpha=0.2
            )

            self.daily_ax.spines["top"].set_visible(False)
            self.daily_ax.spines["right"].set_visible(False)

            self.daily_ax.tick_params(
                axis="x",
                rotation=25,
                labelsize=9
            )

        else:

            self.daily_ax.text(
                0.5, 0.5,
                "No sales data available",
                ha="center",
                va="center",
                transform=self.daily_ax.transAxes
            )

        self.daily_figure.tight_layout()
        self.daily_canvas.draw()

    # ------------------------------------------------
    # Best-selling products chart
    # ------------------------------------------------

    def update_top_products_chart(self):

        data = get_top_products()

        self.top_ax.clear()

        if not data.empty:

            chart_data = data.head(7).sort_values(
                "units_sold",
                ascending=True
            )

            self.top_ax.barh(
                chart_data["product_name"].astype(str),
                chart_data["units_sold"],
                height=0.55
            )

            self.top_ax.set_xlabel("Units Sold")

            self.top_ax.spines["top"].set_visible(False)
            self.top_ax.spines["right"].set_visible(False)

            self.top_ax.grid(
                axis="x",
                alpha=0.2
            )

            self.top_ax.tick_params(
                axis="y",
                labelsize=9
            )

        else:

            self.top_ax.text(
                0.5, 0.5,
                "No sales data available",
                ha="center",
                va="center",
                transform=self.top_ax.transAxes
            )

        self.top_figure.tight_layout()
        self.top_canvas.draw()

    # ------------------------------------------------
    # Category revenue chart
    # ------------------------------------------------

    def update_category_chart(self):

        data = get_category_performance()

        self.category_ax.clear()

        if not data.empty:

            valid_data = data[
                data["revenue"] > 0
            ]

            if not valid_data.empty:

                wedges, _ = self.category_ax.pie(
                    valid_data["revenue"],
                    startangle=90,
                    wedgeprops={
                        "width": 0.42,
                        "edgecolor": "white"
                    }
                )

                self.category_ax.legend(
                    wedges,
                    [
                        f"{category} (€{revenue:.2f})"
                        for category, revenue in zip(
                            valid_data["category"],
                            valid_data["revenue"]
                        )
                    ],
                    loc="center left",
                    bbox_to_anchor=(0.88, 0.5),
                    frameon=False,
                    fontsize=9
                )

                self.category_ax.set_aspect("equal")

            else:

                self.category_ax.text(
                    0.5, 0.5,
                    "No revenue available",
                    ha="center",
                    va="center",
                    transform=self.category_ax.transAxes
                )

        else:

            self.category_ax.text(
                0.5, 0.5,
                "No category data available",
                ha="center",
                va="center",
                transform=self.category_ax.transAxes
            )

        self.category_figure.tight_layout()
        self.category_canvas.draw()

    # ------------------------------------------------
    # Inventory data handling
    # ------------------------------------------------

    def update_inventory_table(self):

        alerts = get_inventory_alerts()

        # Convert a pandas DataFrame into actual rows.
        if hasattr(alerts, "itertuples"):
            alerts = list(
                alerts.itertuples(
                    index=False,
                    name=None
                )
            )
        else:
            alerts = list(alerts)

        self.alert_table.setRowCount(len(alerts))

        for row, product in enumerate(alerts):

            values = [
                str(product[0]),
                str(product[1]),
                str(product[2]),
                str(product[3])
            ]

            for column, value in enumerate(values):

                cell = QTableWidgetItem(value)

                cell.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if column == 2:
                    cell.setForeground(
                        QColor("#B45309")
                    )

                self.alert_table.setItem(
                    row, column, cell
                )

        self.alert_table.resizeRowsToContents()

    # ------------------------------------------------
    # Refresh all analytics
    # ------------------------------------------------

    def refresh_analytics(self):

        self.update_metrics()
        self.update_daily_chart()
        self.update_top_products_chart()
        self.update_category_chart()
        self.update_inventory_table()
