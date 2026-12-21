
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QFrame,
)
from PySide6.QtCore import Qt

class HelixCommerceWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("HelixCommerce | Business Dashboard")
        self.setMinimumSize(1100, 700)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setObjectName("sidebar")

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 25, 18, 20)
        sidebar_layout.setSpacing(12)

        logo = QLabel("HELIXCOMMERCE")
        logo.setObjectName("logo")
        sidebar_layout.addWidget(logo)

        subtitle = QLabel("AI Business Platform")
        subtitle.setObjectName("subtitle")
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(25)

        # Main content area
        self.pages = QStackedWidget()

        navigation_items = [
            "Dashboard",
            "Business Configuration",
            "Products & Inventory",
            "Knowledge Base",
            "Agent Management",
            "Sales Agent",
            "Customer Support",
            "Cart Recovery",
            "Lead & Booking",
            "Approvals & Audit",
            "Workflows & Analytics",
            "Settings",
        ]

        for index, item in enumerate(navigation_items):
            button = QPushButton(item)
            button.setObjectName("nav_button")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, page=index: self.change_page(page)
            )

            sidebar_layout.addWidget(button)

            page = self.create_page(item, index)
            self.pages.addWidget(page)

        sidebar_layout.addStretch()

        version = QLabel("HelixCommerce | FYP")
        version.setObjectName("version")
        sidebar_layout.addWidget(version)

        # Content layout
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(30, 25, 30, 25)

        content_layout.addWidget(self.pages)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F6FA;
            }

            #sidebar {
                background-color: #172033;
            }

            #logo {
                color: white;
                font-size: 20px;
                font-weight: bold;
            }

            #subtitle {
                color: #AAB4C8;
                font-size: 12px;
            }

            #nav_button {
                background-color: transparent;
                color: #DCE3F0;
                border: none;
                border-radius: 6px;
                padding: 11px;
                text-align: left;
                font-size: 13px;
            }

            #nav_button:hover {
                background-color: #2C3B58;
                color: white;
            }

            #version {
                color: #AAB4C8;
                font-size: 11px;
            }

            #page_title {
                color: #172033;
                font-size: 26px;
                font-weight: bold;
            }

            #page_description {
                color: #68748A;
                font-size: 14px;
            }

            #status_card {
                background-color: white;
                border-radius: 10px;
                padding: 20px;
            }
        """)

    def create_page(self, title, index):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(18)

        heading = QLabel(title)
        heading.setObjectName("page_title")
        layout.addWidget(heading)

        if index == 0:
            description = QLabel(
                "Welcome to HelixCommerce. Manage your e-commerce "
                "business through one platform."
            )
        else:
            description = QLabel(
                f"{title} module. This section will be connected "
                "to the backend during implementation."
            )

        description.setObjectName("page_description")
        description.setWordWrap(True)
        layout.addWidget(description)

        if index == 0:
            card = QFrame()
            card.setObjectName("status_card")

            card_layout = QVBoxLayout(card)

            status_title = QLabel("Application Status")
            status_title.setStyleSheet(
                "font-size: 16px; font-weight: bold; color: #172033;"
            )

            status_text = QLabel(
                "Desktop interface initialized successfully.\n"
                "Backend integration: Pending."
            )
            status_text.setStyleSheet(
                "font-size: 13px; color: #68748A;"
            )

            card_layout.addWidget(status_title)
            card_layout.addWidget(status_text)

            layout.addSpacing(15)
            layout.addWidget(card)

        layout.addStretch()
        return page

    def change_page(self, index):
        self.pages.setCurrentIndex(index)

def main():
    app = QApplication(sys.argv)

    window = HelixCommerceWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()