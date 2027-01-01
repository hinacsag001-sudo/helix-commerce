
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDoubleSpinBox, QFormLayout,
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QStackedWidget,
    QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget
)

from helixcommerce.database.connection import SessionLocal
from helixcommerce.database.models import (
    Business,
    KnowledgeBase,
    KnowledgeEmbedding,
    Order,
    Product,
)
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout,
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QStackedWidget,
    QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget
)

from helixcommerce.desktop.api_client import HelixAPIClient


class HelixCommerceWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("HelixCommerce | Business Dashboard")
        self.setMinimumSize(1100, 700)

        self.stat_labels = {}
        self.business_selector = None
        self.business_fields = {}

        self.product_business_selector = None
        self.product_table = None
        self.product_fields = {}
        self.selected_product_id = None

        self.knowledge_business_selector = None
        self.knowledge_table = None
        self.knowledge_fields = {}
        self.knowledge_search = None
        self.selected_knowledge_id = None

        # Agent Management initialization
        self.api_client = HelixAPIClient()
        self.agent_email = None
        self.agent_password = None
        self.agent_login_status = None
        self.agent_checkboxes = {}

        # Build UI after initializing application state
        self.setup_ui()

    # ==================================================
    # MAIN WINDOW
    # ==================================================

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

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
                lambda checked=False, page=index:
                self.change_page(page)
            )

            sidebar_layout.addWidget(button)
            self.pages.addWidget(self.create_page(item, index))

        sidebar_layout.addStretch()

        version = QLabel("HelixCommerce | FYP")
        version.setObjectName("version")
        sidebar_layout.addWidget(version)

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

            QLineEdit, QTextEdit, QComboBox,
            QDoubleSpinBox, QSpinBox {
                background-color: white;
                border: 1px solid #D7DCE5;
                border-radius: 5px;
                padding: 7px;
                color: #172033;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #D7DCE5;
                gridline-color: #E5E8EF;
                selection-background-color: #DCE6F5;
                selection-color: #172033;
            }

            QPushButton {
                background-color: #2C3B58;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 9px 14px;
            }

            QPushButton:hover {
                background-color: #405579;
            }
        """)

    # ==================================================
    # PAGE CREATION
    # ==================================================

    def create_page(self, title, index):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(15)

        heading = QLabel(title)
        heading.setObjectName("page_title")
        layout.addWidget(heading)

        descriptions = {
            0: "Welcome to HelixCommerce. Manage your e-commerce business.",
            1: "View and update your business information.",
            2: "Add, view, edit, delete products and manage stock.",
            3: "Manage business knowledge articles for AI agents.",
        }

        description = QLabel(
            descriptions.get(
                index,
                "Ask customer questions and check order status using the support agent."
            )
        )

        description.setObjectName("page_description")
        description.setWordWrap(True)
        layout.addWidget(description)

        if index == 0:
            self.build_dashboard(layout)

        elif index == 1:
            self.build_business_configuration(layout)

        elif index == 2:
            self.build_products_inventory(layout)

        elif index == 3:
            self.build_knowledge_base(layout)
        elif index == 4:
            self.build_agent_management(layout)
        elif index == 5:
            self.build_sales_agent(layout)

        elif index == 6:
            self.build_service_agent(layout)
        else:
            placeholder = QLabel(
                "This module is not connected yet."
            )
            placeholder.setWordWrap(True)
            layout.addWidget(placeholder)

        layout.addStretch()
        return page

    # ==================================================
    # DASHBOARD
    # ==================================================

    def build_dashboard(self, layout):

        stats_layout = QHBoxLayout()

        stats_layout.addWidget(
            self.create_stat_card("Total Products", "products")
        )

        stats_layout.addWidget(
            self.create_stat_card("Total Businesses", "businesses")
        )

        stats_layout.addWidget(
            self.create_stat_card("Knowledge Articles", "knowledge")
        )

        stats_layout.addWidget(
            self.create_stat_card("Total Orders", "orders")
        )

        layout.addLayout(stats_layout)

        refresh_button = QPushButton("Refresh Dashboard")
        refresh_button.clicked.connect(self.refresh_dashboard_stats)
        layout.addWidget(refresh_button)

        self.refresh_dashboard_stats()

    def create_stat_card(self, title, key):

        card = QFrame()
        card.setObjectName("status_card")

        card_layout = QVBoxLayout(card)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "font-size: 13px; color: #68748A;"
        )

        value_label = QLabel("0")
        value_label.setStyleSheet(
            "font-size: 26px; font-weight: bold;"
        )

        self.stat_labels[key] = value_label

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        return card

    def refresh_dashboard_stats(self):

        db = SessionLocal()

        try:
            stats = {
                "products": db.query(Product).count(),
                "businesses": db.query(Business).count(),
                "knowledge": db.query(KnowledgeBase).count(),
                "orders": db.query(Order).count(),
            }

            for key, value in stats.items():
                if key in self.stat_labels:
                    self.stat_labels[key].setText(str(value))

        except Exception as error:
            print("Dashboard error:", error)

        finally:
            db.close()

    # ==================================================
    # BUSINESS CONFIGURATION
    # ==================================================

    def build_business_configuration(self, layout):

        layout.addWidget(QLabel("Select Business"))

        self.business_selector = QComboBox()
        layout.addWidget(self.business_selector)

        form = QFormLayout()

        self.business_fields = {
            "name": QLineEdit(),
            "industry": QLineEdit(),
            "description": QTextEdit(),
            "currency": QLineEdit(),
            "timezone": QLineEdit(),
            "website": QLineEdit(),
        }

        self.business_fields["description"].setMaximumHeight(90)

        form.addRow("Business Name", self.business_fields["name"])
        form.addRow("Industry", self.business_fields["industry"])
        form.addRow("Description", self.business_fields["description"])
        form.addRow("Currency", self.business_fields["currency"])
        form.addRow("Timezone", self.business_fields["timezone"])
        form.addRow("Website", self.business_fields["website"])

        layout.addLayout(form)

        save_button = QPushButton("Save Business Changes")
        save_button.clicked.connect(self.save_business_changes)
        layout.addWidget(save_button)

        self.business_selector.currentIndexChanged.connect(
            self.load_selected_business
        )

        self.load_businesses()

    def load_businesses(self):

        db = SessionLocal()

        try:
            businesses = (
                db.query(Business)
                .order_by(Business.id)
                .all()
            )

            self.business_selector.blockSignals(True)
            self.business_selector.clear()

            for business in businesses:
                self.business_selector.addItem(
                    f"{business.name} (ID: {business.id})",
                    business.id
                )

            self.business_selector.blockSignals(False)

            if businesses:
                self.load_selected_business()
            else:
                self.clear_business_fields()

        except Exception as error:
            self.business_selector.blockSignals(False)
            QMessageBox.critical(self, "Database Error", str(error))

        finally:
            db.close()

    def clear_business_fields(self):

        for field in self.business_fields.values():
            field.clear()

    def load_selected_business(self, index=None):

        business_id = self.business_selector.currentData()

        if business_id is None:
            self.clear_business_fields()
            return

        db = SessionLocal()

        try:
            business = (
                db.query(Business)
                .filter(Business.id == business_id)
                .first()
            )

            if business is None:
                return

            self.business_fields["name"].setText(business.name or "")
            self.business_fields["industry"].setText(
                business.industry or ""
            )
            self.business_fields["description"].setPlainText(
                business.description or ""
            )
            self.business_fields["currency"].setText(
                business.currency or ""
            )
            self.business_fields["timezone"].setText(
                business.timezone or ""
            )
            self.business_fields["website"].setText(
                business.website or ""
            )

        except Exception as error:
            QMessageBox.critical(self, "Database Error", str(error))

        finally:
            db.close()

    def save_business_changes(self):

        business_id = self.business_selector.currentData()

        if business_id is None:
            QMessageBox.warning(
                self, "No Business", "Select a business first."
            )
            return

        name = self.business_fields["name"].text().strip()

        if not name:
            QMessageBox.warning(
                self, "Validation Error", "Business name is required."
            )
            return

        db = SessionLocal()

        try:
            business = (
                db.query(Business)
                .filter(Business.id == business_id)
                .first()
            )

            if business is None:
                return

            business.name = name
            business.industry = (
                self.business_fields["industry"].text().strip()
            )
            business.description = (
                self.business_fields["description"].toPlainText().strip()
            )
            business.currency = (
                self.business_fields["currency"].text().strip()
            )
            business.timezone = (
                self.business_fields["timezone"].text().strip()
            )
            business.website = (
                self.business_fields["website"].text().strip()
            )

            db.commit()

            QMessageBox.information(
                self, "Success", "Business updated successfully!"
            )

            self.load_businesses()
            selected_index = self.business_selector.findData(business_id)

            if selected_index >= 0:
                self.business_selector.setCurrentIndex(selected_index)

            self.refresh_dashboard_stats()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(self, "Save Error", str(error))

        finally:
            db.close()

    # ==================================================
    # PRODUCTS & INVENTORY
    # ==================================================

    def build_products_inventory(self, layout):

        layout.addWidget(QLabel("Select Business"))

        self.product_business_selector = QComboBox()
        self.product_business_selector.currentIndexChanged.connect(
            self.load_products
        )

        layout.addWidget(self.product_business_selector)

        self.product_table = QTableWidget()
        self.product_table.setColumnCount(6)

        self.product_table.setHorizontalHeaderLabels([
            "ID", "Product Name", "Category",
            "Price", "Stock", "Description"
        ])

        self.product_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.product_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.product_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.product_table.horizontalHeader().setStretchLastSection(True)
        self.product_table.itemSelectionChanged.connect(
            self.load_selected_product
        )

        layout.addWidget(self.product_table, 2)

        form = QFormLayout()

        self.product_fields = {
            "name": QLineEdit(),
            "category": QLineEdit(),
            "description": QTextEdit(),
            "price": QDoubleSpinBox(),
            "stock_quantity": QSpinBox(),
        }

        self.product_fields["description"].setMaximumHeight(65)
        self.product_fields["price"].setDecimals(2)
        self.product_fields["price"].setRange(0, 999999999)
        self.product_fields["stock_quantity"].setRange(0, 999999999)

        form.addRow("Product Name *", self.product_fields["name"])
        form.addRow("Category", self.product_fields["category"])
        form.addRow("Description", self.product_fields["description"])
        form.addRow("Price *", self.product_fields["price"])
        form.addRow("Stock Quantity *", self.product_fields["stock_quantity"])

        layout.addLayout(form)

        buttons = QHBoxLayout()

        actions = [
            ("Add Product", self.add_product),
            ("Update Selected", self.update_product),
            ("Delete Selected", self.delete_product),
            ("Clear Form", self.clear_product_form),
            ("Refresh Products", self.load_products),
        ]

        for label, callback in actions:
            button = QPushButton(label)
            button.clicked.connect(callback)
            buttons.addWidget(button)

        layout.addLayout(buttons)
        self.load_product_businesses()

    def load_product_businesses(self):

        db = SessionLocal()

        try:
            businesses = (
                db.query(Business)
                .order_by(Business.id)
                .all()
            )

            self.product_business_selector.blockSignals(True)
            self.product_business_selector.clear()

            for business in businesses:
                self.product_business_selector.addItem(
                    f"{business.name} (ID: {business.id})",
                    business.id
                )

            self.product_business_selector.blockSignals(False)
            self.load_products()

        except Exception as error:
            self.product_business_selector.blockSignals(False)
            QMessageBox.critical(self, "Database Error", str(error))

        finally:
            db.close()

    def load_products(self, index=None):

        if self.product_table is None:
            return

        business_id = self.product_business_selector.currentData()

        self.product_table.setRowCount(0)
        self.clear_product_form()

        if business_id is None:
            return

        db = SessionLocal()

        try:
            products = (
                db.query(Product)
                .filter(Product.business_id == business_id)
                .order_by(Product.id.desc())
                .all()
            )

            self.product_table.setRowCount(len(products))

            for row, product in enumerate(products):

                values = [
                    product.id,
                    product.name or "",
                    product.category or "",
                    product.price if product.price is not None else 0,
                    product.stock_quantity or 0,
                    product.description or "",
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setData(
                            Qt.ItemDataRole.UserRole, product.id
                        )

                    self.product_table.setItem(row, column, item)

            self.product_table.resizeColumnsToContents()

        except Exception as error:
            QMessageBox.critical(self, "Products Error", str(error))

        finally:
            db.close()

        self.refresh_dashboard_stats()

    def load_selected_product(self):

        selected_items = self.product_table.selectedItems()

        if not selected_items:
            self.selected_product_id = None
            return

        row = selected_items[0].row()
        id_item = self.product_table.item(row, 0)

        if id_item is None:
            return

        product_id = id_item.data(Qt.ItemDataRole.UserRole)
        business_id = self.product_business_selector.currentData()

        if product_id is None or business_id is None:
            return

        db = SessionLocal()

        try:
            product = (
                db.query(Product)
                .filter(
                    Product.id == product_id,
                    Product.business_id == business_id
                )
                .first()
            )

            if product is None:
                return

            self.selected_product_id = product.id
            self.product_fields["name"].setText(product.name or "")
            self.product_fields["category"].setText(product.category or "")
            self.product_fields["description"].setPlainText(
                product.description or ""
            )
            self.product_fields["price"].setValue(
                float(product.price or 0)
            )
            self.product_fields["stock_quantity"].setValue(
                int(product.stock_quantity or 0)
            )

        except Exception as error:
            QMessageBox.critical(self, "Product Error", str(error))

        finally:
            db.close()

    def validate_product_form(self):

        name = self.product_fields["name"].text().strip()
        business_id = self.product_business_selector.currentData()

        if not name:
            QMessageBox.warning(
                self, "Validation Error", "Product name is required."
            )
            return None

        if business_id is None:
            QMessageBox.warning(
                self, "No Business", "Select a business first."
            )
            return None

        return {
            "business_id": business_id,
            "name": name,
            "category": self.product_fields["category"].text().strip() or None,
            "description": (
                self.product_fields["description"].toPlainText().strip()
                or None
            ),
            "price": self.product_fields["price"].value(),
            "stock_quantity": self.product_fields["stock_quantity"].value(),
        }

    def add_product(self):

        data = self.validate_product_form()

        if data is None:
            return

        db = SessionLocal()

        try:
            db.add(Product(**data))
            db.commit()

            QMessageBox.information(
                self, "Success", "Product added successfully."
            )

            self.clear_product_form()
            self.load_products()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(self, "Add Product Error", str(error))

        finally:
            db.close()

    def update_product(self):

        if self.selected_product_id is None:
            QMessageBox.warning(
                self, "Select Product",
                "Select a product from the table first."
            )
            return

        data = self.validate_product_form()

        if data is None:
            return

        db = SessionLocal()

        try:
            product = (
                db.query(Product)
                .filter(
                    Product.id == self.selected_product_id,
                    Product.business_id == data["business_id"]
                )
                .first()
            )

            if product is None:
                QMessageBox.warning(
                    self, "Not Found", "Selected product was not found."
                )
                return

            for field in (
                "name", "category", "description",
                "price", "stock_quantity"
            ):
                setattr(product, field, data[field])

            db.commit()

            QMessageBox.information(
                self, "Success", "Product updated successfully."
            )

            self.clear_product_form()
            self.load_products()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(self, "Update Product Error", str(error))

        finally:
            db.close()

    def delete_product(self):

        if self.selected_product_id is None:
            QMessageBox.warning(
                self, "Select Product",
                "Select a product from the table first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this product?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        business_id = self.product_business_selector.currentData()
        db = SessionLocal()

        try:
            product = (
                db.query(Product)
                .filter(
                    Product.id == self.selected_product_id,
                    Product.business_id == business_id
                )
                .first()
            )

            if product is None:
                return

            db.delete(product)
            db.commit()

            QMessageBox.information(
                self, "Success", "Product deleted successfully."
            )

            self.clear_product_form()
            self.load_products()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(self, "Delete Product Error", str(error))

        finally:
            db.close()

    def clear_product_form(self):

        self.selected_product_id = None

        if not self.product_fields:
            return

        self.product_fields["name"].clear()
        self.product_fields["category"].clear()
        self.product_fields["description"].clear()
        self.product_fields["price"].setValue(0)
        self.product_fields["stock_quantity"].setValue(0)

        if self.product_table is not None:
            self.product_table.clearSelection()

    # ==================================================
    # KNOWLEDGE BASE
    # ==================================================

    def build_knowledge_base(self, layout):

        layout.addWidget(QLabel("Select Business"))

        self.knowledge_business_selector = QComboBox()
        self.knowledge_business_selector.currentIndexChanged.connect(
            self.load_knowledge_articles
        )
        layout.addWidget(self.knowledge_business_selector)

        self.knowledge_search = QLineEdit()
        self.knowledge_search.setPlaceholderText(
            "Search articles by title or category..."
        )
        self.knowledge_search.textChanged.connect(
            self.load_knowledge_articles
        )
        layout.addWidget(self.knowledge_search)

        self.knowledge_table = QTableWidget()
        self.knowledge_table.setColumnCount(4)
        self.knowledge_table.setHorizontalHeaderLabels([
            "ID", "Title", "Category", "Content"
        ])

        self.knowledge_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.knowledge_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.knowledge_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.knowledge_table.horizontalHeader().setStretchLastSection(True)
        self.knowledge_table.itemSelectionChanged.connect(
            self.load_selected_knowledge
        )

        layout.addWidget(self.knowledge_table, 2)

        form = QFormLayout()

        self.knowledge_fields = {
            "title": QLineEdit(),
            "category": QLineEdit(),
            "content": QTextEdit(),
        }

        self.knowledge_fields["content"].setMinimumHeight(130)
        self.knowledge_fields["content"].setMaximumHeight(180)

        form.addRow("Article Title *", self.knowledge_fields["title"])
        form.addRow("Category *", self.knowledge_fields["category"])
        form.addRow("Content *", self.knowledge_fields["content"])

        layout.addLayout(form)

        buttons = QHBoxLayout()

        actions = [
            ("Add Article", self.add_knowledge_article),
            ("Update Selected", self.update_knowledge_article),
            ("Delete Selected", self.delete_knowledge_article),
            ("Clear Form", self.clear_knowledge_form),
            ("Refresh Articles", self.load_knowledge_articles),
        ]

        for label, callback in actions:
            button = QPushButton(label)
            button.clicked.connect(callback)
            buttons.addWidget(button)

        layout.addLayout(buttons)

        self.load_knowledge_businesses()

    def load_knowledge_businesses(self):

        db = SessionLocal()

        try:
            businesses = (
                db.query(Business)
                .order_by(Business.id)
                .all()
            )

            self.knowledge_business_selector.blockSignals(True)
            self.knowledge_business_selector.clear()

            for business in businesses:
                self.knowledge_business_selector.addItem(
                    f"{business.name} (ID: {business.id})",
                    business.id
                )

            self.knowledge_business_selector.blockSignals(False)
            self.load_knowledge_articles()

        except Exception as error:
            self.knowledge_business_selector.blockSignals(False)
            QMessageBox.critical(
                self, "Knowledge Base Error", str(error)
            )

        finally:
            db.close()

    def load_knowledge_articles(self, index=None):

        if self.knowledge_table is None:
            return

        business_id = self.knowledge_business_selector.currentData()

        self.knowledge_table.setRowCount(0)
        self.clear_knowledge_form()

        if business_id is None:
            return

        search_text = self.knowledge_search.text().strip().lower()

        db = SessionLocal()

        try:
            query = (
                db.query(KnowledgeBase)
                .filter(KnowledgeBase.business_id == business_id)
            )

            articles = query.order_by(KnowledgeBase.id.desc()).all()

            if search_text:
                articles = [
                    article for article in articles
                    if search_text in (article.title or "").lower()
                    or search_text in (article.category or "").lower()
                ]

            self.knowledge_table.setRowCount(len(articles))

            for row, article in enumerate(articles):

                values = [
                    article.id,
                    article.title,
                    article.category,
                    article.content
                ]

                for column, value in enumerate(values):

                    display_value = str(value or "")

                    if column == 3 and len(display_value) > 100:
                        display_value = display_value[:100] + "..."

                    item = QTableWidgetItem(display_value)

                    if column == 0:
                        item.setData(
                            Qt.ItemDataRole.UserRole,
                            article.id
                        )

                    self.knowledge_table.setItem(row, column, item)

            self.knowledge_table.resizeColumnsToContents()

        except Exception as error:
            QMessageBox.critical(
                self, "Knowledge Base Error", str(error)
            )

        finally:
            db.close()

        self.refresh_dashboard_stats()

    def load_selected_knowledge(self):

        selected_items = self.knowledge_table.selectedItems()

        if not selected_items:
            self.selected_knowledge_id = None
            return

        row = selected_items[0].row()
        id_item = self.knowledge_table.item(row, 0)

        if id_item is None:
            return

        article_id = id_item.data(Qt.ItemDataRole.UserRole)
        business_id = self.knowledge_business_selector.currentData()

        if article_id is None or business_id is None:
            return

        db = SessionLocal()

        try:
            article = (
                db.query(KnowledgeBase)
                .filter(
                    KnowledgeBase.id == article_id,
                    KnowledgeBase.business_id == business_id
                )
                .first()
            )

            if article is None:
                return

            self.selected_knowledge_id = article.id

            self.knowledge_fields["title"].setText(article.title or "")
            self.knowledge_fields["category"].setText(
                article.category or ""
            )
            self.knowledge_fields["content"].setPlainText(
                article.content or ""
            )

        except Exception as error:
            QMessageBox.critical(
                self, "Article Error", str(error)
            )

        finally:
            db.close()

    def validate_knowledge_form(self):

        title = self.knowledge_fields["title"].text().strip()
        category = self.knowledge_fields["category"].text().strip()
        content = (
            self.knowledge_fields["content"].toPlainText().strip()
        )

        business_id = self.knowledge_business_selector.currentData()

        if business_id is None:
            QMessageBox.warning(
                self, "No Business", "Select a business first."
            )
            return None

        if not title:
            QMessageBox.warning(
                self, "Validation Error", "Article title is required."
            )
            return None

        if len(title) > 200:
            QMessageBox.warning(
                self, "Validation Error",
                "Title cannot exceed 200 characters."
            )
            return None

        if not category:
            QMessageBox.warning(
                self, "Validation Error", "Category is required."
            )
            return None

        if len(category) > 100:
            QMessageBox.warning(
                self, "Validation Error",
                "Category cannot exceed 100 characters."
            )
            return None

        if not content:
            QMessageBox.warning(
                self, "Validation Error", "Article content is required."
            )
            return None

        if len(content) > 5000:
            QMessageBox.warning(
                self, "Validation Error",
                "Content cannot exceed 5000 characters."
            )
            return None

        return {
            "business_id": business_id,
            "title": title,
            "category": category,
            "content": content,
        }

    def add_knowledge_article(self):

        data = self.validate_knowledge_form()

        if data is None:
            return

        db = SessionLocal()

        try:
            article = KnowledgeBase(**data)

            db.add(article)
            db.commit()

            QMessageBox.information(
                self, "Success", "Knowledge article added successfully."
            )

            self.clear_knowledge_form()
            self.load_knowledge_articles()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(
                self, "Add Article Error", str(error)
            )

        finally:
            db.close()

    def update_knowledge_article(self):

        if self.selected_knowledge_id is None:
            QMessageBox.warning(
                self, "Select Article",
                "Select an article from the table first."
            )
            return

        data = self.validate_knowledge_form()

        if data is None:
            return

        db = SessionLocal()

        try:
            article = (
                db.query(KnowledgeBase)
                .filter(
                    KnowledgeBase.id == self.selected_knowledge_id,
                    KnowledgeBase.business_id == data["business_id"]
                )
                .first()
            )

            if article is None:
                QMessageBox.warning(
                    self, "Not Found", "Article was not found."
                )
                return

            article.title = data["title"]
            article.category = data["category"]
            article.content = data["content"]

            db.commit()

            QMessageBox.information(
                self, "Success", "Knowledge article updated successfully."
            )

            self.clear_knowledge_form()
            self.load_knowledge_articles()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(
                self, "Update Article Error", str(error)
            )

        finally:
            db.close()

    def delete_knowledge_article(self):

        if self.selected_knowledge_id is None:
            QMessageBox.warning(
                self, "Select Article",
                "Select an article from the table first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this knowledge article?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        business_id = self.knowledge_business_selector.currentData()
        db = SessionLocal()

        try:
            article = (
                db.query(KnowledgeBase)
                .filter(
                    KnowledgeBase.id == self.selected_knowledge_id,
                    KnowledgeBase.business_id == business_id
                )
                .first()
            )

            if article is None:
                QMessageBox.warning(
                    self, "Not Found", "Article was not found."
                )
                return

            # Delete the associated embedding first.
            db.query(KnowledgeEmbedding).filter(
                KnowledgeEmbedding.document_id == article.id
            ).delete(synchronize_session=False)

            db.delete(article)
            db.commit()

            QMessageBox.information(
                self, "Success", "Knowledge article deleted successfully."
            )

            self.clear_knowledge_form()
            self.load_knowledge_articles()

        except Exception as error:
            db.rollback()
            QMessageBox.critical(
                self, "Delete Article Error", str(error)
            )

        finally:
            db.close()

    def clear_knowledge_form(self):

        self.selected_knowledge_id = None

        if not self.knowledge_fields:
            return

        self.knowledge_fields["title"].clear()
        self.knowledge_fields["category"].clear()
        self.knowledge_fields["content"].clear()

        if self.knowledge_table is not None:
            self.knowledge_table.clearSelection()

    # ==================================================
    # AGENT MANAGEMENT
    # ==================================================

    def build_agent_management(self, layout):

        layout.addWidget(QLabel("Owner / Admin Login"))

        login_form = QFormLayout()

        self.agent_email = QLineEdit()
        self.agent_email.setPlaceholderText("Enter registered email")

        self.agent_password = QLineEdit()
        self.agent_password.setPlaceholderText("Enter password")
        self.agent_password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        login_form.addRow("Email", self.agent_email)
        login_form.addRow("Password", self.agent_password)

        layout.addLayout(login_form)

        self.agent_login_button = QPushButton("Login to HelixCommerce API")
        self.agent_login_button.clicked.connect(
            self.login_agent_management
        )
        layout.addWidget(self.agent_login_button)

        self.agent_login_status = QLabel("Not connected")
        layout.addWidget(self.agent_login_status)

        layout.addSpacing(15)
        layout.addWidget(QLabel("Available Agents"))

        self.agent_checkboxes = {}

        for agent_name, display_name in [
            ("support", "Support Agent"),
            ("sales", "Sales Agent"),
        ]:

            checkbox = QCheckBox(display_name)
            checkbox.setEnabled(False)

            checkbox.toggled.connect(
                lambda enabled, name=agent_name:
                self.update_agent_status(name, enabled)
            )

            self.agent_checkboxes[agent_name] = checkbox
            layout.addWidget(checkbox)

        refresh_button = QPushButton("Refresh Agents")
        refresh_button.clicked.connect(
            self.load_agent_configurations
        )
        layout.addWidget(refresh_button)

    def login_agent_management(self):

        email = self.agent_email.text().strip()
        password = self.agent_password.text()

        if not email or not password:
            QMessageBox.warning(
                self,
                "Login Required",
                "Enter your email and password."
            )
            return

        try:
            self.api_client.login(email, password)

            self.agent_password.clear()

            self.agent_login_status.setText(
                f"Connected as {email}"
            )

            for checkbox in self.agent_checkboxes.values():
                checkbox.setEnabled(True)

            self.load_agent_configurations()

        except Exception as error:

            self.agent_login_status.setText("Connection failed")

            QMessageBox.critical(
                self,
                "Login Error",
                self.get_api_error_message(error)
            )

    def load_agent_configurations(self):

        if not self.api_client.access_token:
            QMessageBox.warning(
                self,
                "Login Required",
                "Please login before loading agents."
            )
            return

        try:
            data = self.api_client.get_agents()
            agents = data.get("agents", {})

            for agent_name, checkbox in self.agent_checkboxes.items():

                configuration = agents.get(agent_name)

                if configuration is None:
                    continue

                checkbox.blockSignals(True)
                checkbox.setChecked(
                    configuration.get("enabled", False)
                )
                checkbox.blockSignals(False)

            self.agent_login_status.setText(
                f"Connected | Business ID: {data.get('business_id')}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Agent Loading Error",
                self.get_api_error_message(error)
            )

    def update_agent_status(self, agent_name, enabled):

        if not self.api_client.access_token:
            return

        checkbox = self.agent_checkboxes[agent_name]

        try:
            self.api_client.update_agent(
                agent_name,
                enabled
            )

            self.agent_login_status.setText(
                f"{agent_name.title()} Agent updated successfully."
            )

        except Exception as error:

            checkbox.blockSignals(True)
            checkbox.setChecked(not enabled)
            checkbox.blockSignals(False)

            QMessageBox.critical(
                self,
                "Agent Update Error",
                self.get_api_error_message(error)
            )

    def get_api_error_message(self, error):

        response = getattr(error, "response", None)

        if response is not None:
            try:
                detail = response.json().get("detail")
                if detail:
                    return str(detail)
            except Exception:
                pass

        return str(error)

    # ==================================================
    # SALES AGENT
    # ==================================================

    def build_sales_agent(self, layout):

        layout.addWidget(QLabel("Product Recommendation Assistant"))

        layout.addWidget(
            QLabel("Enter a customer's product requirement:")
        )

        self.sales_query_input = QTextEdit()
        self.sales_query_input.setPlaceholderText(
            "Example: I need a black handbag for daily use."
        )
        self.sales_query_input.setFixedHeight(100)

        layout.addWidget(self.sales_query_input)

        self.sales_recommend_button = QPushButton(
            "Find Recommended Products"
        )

        self.sales_recommend_button.clicked.connect(
            self.run_sales_recommendations
        )

        layout.addWidget(self.sales_recommend_button)

        self.sales_status_label = QLabel(
            "Login through Agent Management before using Sales Agent."
        )
        self.sales_status_label.setWordWrap(True)

        layout.addWidget(self.sales_status_label)

        layout.addWidget(QLabel("Recommended Products"))

        self.sales_results = QTextEdit()
        self.sales_results.setReadOnly(True)

        layout.addWidget(self.sales_results)

    def run_sales_recommendations(self):

        if not self.api_client.access_token:
            QMessageBox.warning(
                self,
                "Login Required",
                "Please login through Agent Management first."
            )
            return

        query = self.sales_query_input.toPlainText().strip()

        if not query:
            QMessageBox.warning(
                self,
                "Query Required",
                "Please enter a customer requirement."
            )
            return

        self.sales_recommend_button.setEnabled(False)
        self.sales_status_label.setText("Searching products...")
        self.sales_results.clear()

        try:
            data = self.api_client.get_sales_recommendations(query)

            status = data.get("status")
            products = data.get("products", [])

            if status == "success" and products:

                output = ""

                for index, product in enumerate(products, start=1):

                    output += (
                        f"{index}. {product.get('name', 'Unnamed Product')}\n"
                        f"   Price: {product.get('price')}\n"
                        f"   Category: {product.get('category')}\n"
                        f"   Stock: {product.get('stock_quantity')}\n"
                        f"   Description: {product.get('description') or 'N/A'}\n\n"
                    )

                self.sales_results.setPlainText(output)
                self.sales_status_label.setText(
                    f"{len(products)} matching product(s) found."
                )

            else:
                self.sales_results.setPlainText(
                    data.get("message", "No matching products found.")
                )
                self.sales_status_label.setText("No recommendations found.")

        except Exception as error:

            self.sales_status_label.setText("Request failed.")

            QMessageBox.critical(
                self,
                "Sales Agent Error",
                self.get_api_error_message(error)
            )

        finally:
            self.sales_recommend_button.setEnabled(True)

    def build_service_agent(self, layout):
        title = QLabel("Customer Support Agent")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        description = QLabel(
            "Ask customer questions or check order status."
        )
        layout.addWidget(description)

        self.service_query_input = QTextEdit()
        self.service_query_input.setPlaceholderText(
            "Example: What is your return policy?"
        )
        self.service_query_input.setFixedHeight(100)
        layout.addWidget(self.service_query_input)

        self.service_button = QPushButton("Get Support Response")
        self.service_button.clicked.connect(self.run_service_query)
        layout.addWidget(self.service_button)

        self.service_status_label = QLabel("")
        layout.addWidget(self.service_status_label)

        self.service_result_output = QTextEdit()
        self.service_result_output.setReadOnly(True)
        layout.addWidget(self.service_result_output)

    def run_service_query(self):
        if not self.api_client.access_token:
            QMessageBox.warning(
                self,
                "Login Required",
                "Please login through Agent Management first."
            )
            return

        customer_query = self.service_query_input.toPlainText().strip()

        if not customer_query:
            QMessageBox.warning(
                self,
                "Empty Query",
                "Please enter a customer question."
            )
            return

        self.service_button.setEnabled(False)
        self.service_status_label.setText("Processing customer query...")
        self.service_result_output.clear()

        try:
            data = self.api_client.get_service_response(customer_query)

            result = data.get("result", {})

            if data.get("status") != "success":
                message = data.get("message", "Service request failed.")
                self.service_result_output.setPlainText(message)
                return

            if not result:
                self.service_result_output.setPlainText(
                    "No support response was returned."
                )
                return

            answer = result.get("answer", "No answer available.")
            intent = result.get("intent", data.get("intent", "Unknown"))
            confidence = result.get("confidence", "Not available")
            sources = result.get("sources", [])

            output = (
                f"Intent: {intent}\n"
                f"Confidence: {confidence}\n\n"
                f"Answer:\n{answer}"
            )

            if sources:
                output += "\n\nSources:"
                for source in sources:
                    output += f"\n- {source.get('title', 'Knowledge Base')}"

            self.service_result_output.setPlainText(output)
            self.service_status_label.setText("Response received.")

        except Exception as error:
            self.service_status_label.setText("Request failed.")
            QMessageBox.critical(
                self,
                "Service Agent Error",
                self.get_api_error_message(error)
            )

        finally:
            self.service_button.setEnabled(True)


    # ==================================================
    # NAVIGATION
    # ==================================================

    def change_page(self, index):

        self.pages.setCurrentIndex(index)

        if index == 0:
            self.refresh_dashboard_stats()

        elif index == 1:
            self.load_businesses()

        elif index == 2:
            self.load_product_businesses()

        elif index == 3:
            self.load_knowledge_businesses()
        elif index == 4:
            if self.api_client.access_token:
                self.load_agent_configurations()


# ======================================================
# APPLICATION ENTRY POINT
# ======================================================

def main():

    app = QApplication(sys.argv)

    window = HelixCommerceWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
