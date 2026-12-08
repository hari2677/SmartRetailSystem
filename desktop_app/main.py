
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
    QButtonGroup,
    QScrollArea
)

from PySide6.QtCore import Qt

from desktop_app.dashboard import Dashboard
from desktop_app.products import ProductsPage
from desktop_app.sales import SalesPage
from desktop_app.analytics import AnalyticsPage


class SmartRetailApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Smart Retail | Business Management")
        self.setMinimumSize(1150, 750)
        self.resize(1350, 850)

        # Main container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # =========================
        # SIDEBAR
        # =========================

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 28, 20, 22)
        sidebar_layout.setSpacing(12)

        logo = QLabel("◆ SMART RETAIL")
        logo.setObjectName("logo")
        sidebar_layout.addWidget(logo)

        subtitle = QLabel("BUSINESS MANAGEMENT")
        subtitle.setObjectName("subtitle")
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(35)

        menu_label = QLabel("MAIN MENU")
        menu_label.setObjectName("menuLabel")
        sidebar_layout.addWidget(menu_label)

        # =========================
        # PAGE CONTENT
        # =========================

        self.stack = QStackedWidget()

        self.pages = [
            ("Dashboard", Dashboard()),
            ("Products", ProductsPage()),
            ("Sales / POS", SalesPage()),
            ("Analytics", AnalyticsPage())
        ]

        self.page_titles = []

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        for index, (name, page) in enumerate(self.pages):

            # Scrollable page area
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidget(page)
            scroll.setObjectName("pageScroll")

            self.stack.addWidget(scroll)

            # Navigation button
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(45)

            self.button_group.addButton(button, index)
            sidebar_layout.addWidget(button)

            self.page_titles.append(name)

            button.clicked.connect(
                lambda checked=False, i=index:
                self.change_page(i)
            )

            if index == 0:
                button.setChecked(True)

        sidebar_layout.addStretch()

        # Sidebar footer
        footer_line = QFrame()
        footer_line.setFrameShape(QFrame.Shape.HLine)
        footer_line.setObjectName("footerLine")
        sidebar_layout.addWidget(footer_line)

        footer = QLabel(
            "SMART RETAIL SYSTEM\n"
            "Business Informatics Project\n"
            "Version 1.0"
        )
        footer.setObjectName("footer")
        sidebar_layout.addWidget(footer)

        # =========================
        # MAIN CONTENT AREA
        # =========================

        content_frame = QFrame()
        content_frame.setObjectName("content")

        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(30, 22, 30, 25)
        content_layout.setSpacing(20)

        # Header
        header = QHBoxLayout()

        self.header_title = QLabel("Dashboard")
        self.header_title.setObjectName("headerTitle")

        header_description = QLabel("Retail Business Intelligence")
        header_description.setObjectName("headerDescription")

        header_left = QVBoxLayout()
        header_left.setSpacing(3)
        header_left.addWidget(self.header_title)
        header_left.addWidget(header_description)

        header.addLayout(header_left)
        header.addStretch()

        status = QLabel("● SYSTEM ONLINE")
        status.setObjectName("systemStatus")
        header.addWidget(status)

        content_layout.addLayout(header)

        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setObjectName("contentDivider")
        content_layout.addWidget(divider)

        # Pages
        content_layout.addWidget(self.stack)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_frame)

        # =========================
        # PROFESSIONAL STYLING
        # =========================

        self.setStyleSheet("""
            QMainWindow {
                background-color: #F3F6FB;
            }

            QWidget {
                font-family: "Segoe UI";
                font-size: 13px;
            }

            /* Sidebar */

            #sidebar {
                background-color: #17243A;
            }

            #logo {
                color: white;
                font-size: 21px;
                font-weight: bold;
                padding: 5px;
            }

            #subtitle {
                color: #94A3B8;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 1px;
                padding-left: 5px;
            }

            #menuLabel {
                color: #71839F;
                font-size: 10px;
                font-weight: bold;
                padding: 5px;
            }

            #navButton {
                color: #C8D2E0;
                background-color: transparent;
                border: none;
                border-radius: 7px;
                text-align: left;
                padding-left: 16px;
                font-size: 14px;
                font-weight: 500;
            }

            #navButton:hover {
                background-color: #263852;
                color: white;
            }

            #navButton:checked {
                background-color: #2563EB;
                color: white;
                font-weight: bold;
            }

            #footerLine {
                color: #34445C;
                background-color: #34445C;
                max-height: 1px;
            }

            #footer {
                color: #8190A6;
                font-size: 11px;
                line-height: 1.5;
                padding: 8px 5px;
            }

            /* Main content */

            #content {
                background-color: #F3F6FB;
            }

            #headerTitle {
                color: #17243A;
                font-size: 25px;
                font-weight: bold;
            }

            #headerDescription {
                color: #7A8799;
                font-size: 12px;
            }

            #systemStatus {
                color: #15803D;
                background-color: #DCFCE7;
                border-radius: 12px;
                padding: 8px 12px;
                font-size: 10px;
                font-weight: bold;
            }

            #contentDivider {
                background-color: #E1E7EF;
                max-height: 1px;
            }

            #pageScroll {
                background-color: transparent;
            }

            QScrollArea {
                border: none;
                background-color: transparent;
            }

            /* Buttons */

            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 9px 14px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton:pressed {
                background-color: #1E40AF;
            }

            /* Input fields */

            QLineEdit, QComboBox, QSpinBox,
            QDoubleSpinBox {
                background-color: white;
                border: 1px solid #D7DFEA;
                border-radius: 6px;
                padding: 7px;
                color: #17243A;
                min-height: 22px;
            }

            QLineEdit:focus, QComboBox:focus,
            QSpinBox:focus, QDoubleSpinBox:focus {
                border: 1px solid #2563EB;
            }

            /* Tables */

            QTableWidget {
                background-color: white;
                alternate-background-color: #F7F9FC;
                border: 1px solid #E1E7EF;
                border-radius: 7px;
                gridline-color: #E8EDF4;
                color: #263449;
                selection-background-color: #DBEAFE;
                selection-color: #17243A;
            }

            QHeaderView::section {
                background-color: #EAF0F7;
                color: #34445C;
                padding: 9px;
                border: none;
                font-weight: bold;
            }

            /* Group boxes */

            QGroupBox {
                background-color: white;
                border: 1px solid #E1E7EF;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                font-weight: bold;
                color: #17243A;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            /* Dialogs */

            QDialog {
                background-color: #F8FAFC;
            }

            QLabel {
                color: #263449;
            }
        """)

    # Change active page
    def change_page(self, index):

        self.stack.setCurrentIndex(index)
        self.header_title.setText(
            self.page_titles[index]
        )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setApplicationName("Smart Retail")
    app.setOrganizationName("Smart Retail Project")

    window = SmartRetailApp()
    window.show()

    sys.exit(app.exec())
