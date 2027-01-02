"""
Auth-first PySide6 Desktop Application for HelixCommerce (FYP-I 40% baseline).

Security invariant: Zero direct SQLite/SessionLocal access anywhere in the UI.
Every action goes through FastAPI with Bearer JWT authentication and server-side RBAC.
"""
import sys
import httpx

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from helixcommerce.desktop.api_client import HelixAPIClient


APP_STYLESHEET = """
QMainWindow, QDialog { background-color: #F7F3E9; color: #45483A; }
#sidebar { background-color: #45483A; }
#logo { color: #F7F3E9; font-size: 19px; font-weight: 800; letter-spacing: 0.5px; }
#role_badge {
    background-color: #702F3D;
    color: #F7F3E9;
    border: 1px solid #A8B58A;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 11px;
    font-weight: 700;
}
#nav_button {
    background-color: transparent;
    color: #E8D8B9;
    border: none;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: left;
    font-size: 13px;
}
#nav_button:hover { background-color: #32352A; color: #F7F3E9; }
#logout_button {
    background-color: #702F3D;
    color: #F7F3E9;
    border: none;
    border-radius: 6px;
    padding: 10px;
    font-weight: 600;
}
#logout_button:hover { background-color: #58232F; color: #F7F3E9; }
#card {
    background-color: #FFFCF6;
    border: 1px solid #E8D8B9;
    border-top: 3px solid #A8B58A;
    border-radius: 10px;
    padding: 18px;
}
#page_title { color: #45483A; font-size: 24px; font-weight: 800; }
#muted { color: #666959; font-size: 13px; }
QLineEdit, QTextEdit, QComboBox, QDoubleSpinBox, QSpinBox {
    background-color: #FFFCF6;
    border: 1px solid #E8D8B9;
    border-radius: 6px;
    padding: 7px;
    color: #45483A;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #702F3D;
}
QTableWidget {
    background-color: #FFFCF6;
    border: 1px solid #E8D8B9;
    gridline-color: #E8D8B9;
    selection-background-color: #E8EDE0;
    selection-color: #45483A;
    color: #45483A;
}
QHeaderView::section {
    background-color: #F2E8D5;
    color: #45483A;
    border: 1px solid #E8D8B9;
    padding: 6px;
    font-weight: 700;
}
QPushButton {
    background-color: #702F3D;
    color: #F7F3E9;
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton:hover { background-color: #58232F; }
QPushButton[secondary="true"] { background-color: #E8D8B9; color: #45483A; }
QPushButton[secondary="true"]:hover { background-color: #DCCAA6; }
QPushButton[danger="true"] { background-color: #702F3D; color: #F7F3E9; border: 1px solid #58232F; }
QPushButton[danger="true"]:hover { background-color: #58232F; }
QCheckBox { color: #45483A; }
QTabWidget::pane { border: 1px solid #E8D8B9; background-color: #FFFCF6; border-radius: 8px; }
QTabBar::tab { background-color: #E8D8B9; color: #45483A; padding: 8px 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 4px; font-weight: 600; }
QTabBar::tab:selected { background-color: #702F3D; color: #F7F3E9; }
"""


def api_error_text(error: Exception) -> str:
    if isinstance(error, httpx.HTTPStatusError):
        try:
            detail = error.response.json().get("detail")
            if detail:
                return str(detail)
        except Exception:
            pass
        return f"Server error ({error.response.status_code})"
    return str(error)


def stat_card(title: str) -> tuple[QFrame, QLabel]:
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    lbl_title = QLabel(title)
    lbl_title.setStyleSheet("color: #666959; font-size: 12px; font-weight: 600;")
    lbl_val = QLabel("0")
    lbl_val.setStyleSheet("color: #702F3D; font-size: 26px; font-weight: 800;")
    layout.addWidget(lbl_title)
    layout.addWidget(lbl_val)
    return card, lbl_val


class LoginWindow(QDialog):
    """Unified auth-first login & business signup dialog."""

    def __init__(self, api_client: HelixAPIClient):
        super().__init__()
        self.api_client = api_client
        self.setWindowTitle("HelixCommerce | Sign In")
        self.setMinimumWidth(460)
        self.setStyleSheet(APP_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(14)

        title = QLabel("HELIXCOMMERCE")
        title.setStyleSheet("font-size: 24px; font-weight: 800; color: #45483A;")
        subtitle = QLabel("Sign in with your email and password. You will be routed to the Admin or Business workspace based on your role.")
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.api_url_input = QLineEdit(self.api_client.base_url)
        url_form = QFormLayout()
        url_form.addRow("Backend API URL", self.api_url_input)
        layout.addLayout(url_form)

        tabs = QTabWidget()

        # Login tab
        login_tab = QWidget()
        login_layout = QFormLayout(login_tab)
        self.login_email = QLineEdit()
        self.login_email.setPlaceholderText("admin@helixcommerce.local or owner@...")
        self.login_password = QLineEdit()
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_status = QLabel("")
        self.login_status.setStyleSheet("color: #702F3D; font-size: 12px;")
        self.login_status.setWordWrap(True)
        login_btn = QPushButton("Sign In")
        login_btn.clicked.connect(self._handle_login)
        self.login_password.returnPressed.connect(self._handle_login)

        login_layout.addRow("Email", self.login_email)
        login_layout.addRow("Password", self.login_password)
        login_layout.addRow(self.login_status)
        login_layout.addRow(login_btn)
        tabs.addTab(login_tab, "Sign In")

        # Register new business tab
        reg_tab = QWidget()
        reg_layout = QFormLayout(reg_tab)
        self.reg_name = QLineEdit()
        self.reg_email = QLineEdit()
        self.reg_password = QLineEdit()
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_business = QLineEdit()
        self.reg_industry = QLineEdit()
        self.reg_status = QLabel("")
        self.reg_status.setStyleSheet("color: #702F3D; font-size: 12px;")
        self.reg_status.setWordWrap(True)
        reg_btn = QPushButton("Create Business Account")
        reg_btn.clicked.connect(self._handle_register)

        reg_layout.addRow("Full Name", self.reg_name)
        reg_layout.addRow("Email", self.reg_email)
        reg_layout.addRow("Password (8+ chars)", self.reg_password)
        reg_layout.addRow("Business Name", self.reg_business)
        reg_layout.addRow("Industry", self.reg_industry)
        reg_layout.addRow(self.reg_status)
        reg_layout.addRow(reg_btn)
        tabs.addTab(reg_tab, "Register Business")

        layout.addWidget(tabs)

    def _handle_login(self):
        self.api_client.set_base_url(self.api_url_input.text().strip() or "http://127.0.0.1:8000")
        email = self.login_email.text().strip()
        password = self.login_password.text()
        if not email or not password:
            self.login_status.setText("Email and password are required.")
            return
        try:
            self.api_client.login(email, password)
            self.accept()
        except Exception as err:
            self.login_status.setText(api_error_text(err))

    def _handle_register(self):
        self.api_client.set_base_url(self.api_url_input.text().strip() or "http://127.0.0.1:8000")
        try:
            self.api_client.register(
                full_name=self.reg_name.text().strip(),
                email=self.reg_email.text().strip(),
                password=self.reg_password.text(),
                business_name=self.reg_business.text().strip(),
                industry=self.reg_industry.text().strip(),
            )
            self.api_client.login(self.reg_email.text().strip(), self.reg_password.text())
            QMessageBox.information(self, "Welcome", "Business account created! Routing to your store dashboard.")
            self.accept()
        except Exception as err:
            self.reg_status.setText(api_error_text(err))


class HelixCommerceWindow(QMainWindow):
    """Role-routed dashboard window: Admin mode vs Business-locked mode."""

    def __init__(self, api_client: HelixAPIClient, on_logout):
        super().__init__()
        self.api_client = api_client
        self.on_logout = on_logout
        self.user = api_client.current_user or {}
        self.role = self.user.get("role", "owner")
        self.is_admin = self.role == "admin"

        self.setWindowTitle(
            f"HelixCommerce | {'Platform Admin' if self.is_admin else self.user.get('business_name', 'Business Dashboard')}"
        )
        self.setMinimumSize(1160, 740)
        self.setStyleSheet(APP_STYLESHEET)

        # Shared widget state
        self.pages = QStackedWidget()
        self.stat_labels: dict[str, QLabel] = {}
        self.selected_product_id = None
        self.selected_kb_id = None
        self.selected_order_id = None
        self.selected_admin_biz_id = None

        self._build_shell()

    def _build_shell(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 22, 18, 18)
        side.setSpacing(8)

        logo = QLabel("HELIXCOMMERCE")
        logo.setObjectName("logo")
        side.addWidget(logo)

        badge_text = (
            f"PLATFORM ADMIN\n{self.user.get('email', '')}"
            if self.is_admin
            else f"{(self.user.get('business_name') or 'My Business').upper()}\n{self.role.upper()} • {self.user.get('email', '')}"
        )
        badge = QLabel(badge_text)
        badge.setObjectName("role_badge")
        badge.setWordWrap(True)
        side.addWidget(badge)
        side.addSpacing(14)

        if self.is_admin:
            nav_items = [
                ("Platform Overview", self._page_admin_overview),
                ("Businesses", self._page_admin_businesses),
                ("Manage Business Data", self._page_admin_inspector),
                ("Users", self._page_admin_users),
                ("Test Storefront Chat", self._page_admin_chat_tester),
            ]
        else:
            nav_items = [
                ("Dashboard", self._page_merchant_dashboard),
                ("My Store Profile", self._page_merchant_profile),
                ("Products & Inventory", self._page_merchant_products),
                ("Knowledge Base", self._page_merchant_kb),
                ("Orders", self._page_merchant_orders),
                ("Agent Management", self._page_merchant_agents),
                ("Sales Agent", self._page_merchant_sales),
                ("Customer Support", self._page_merchant_support),
                ("FYP-II Roadmap (60%)", self._page_roadmap),
            ]

        self._refresh_hooks: dict[int, callable] = {}
        for idx, (label, builder) in enumerate(nav_items):
            btn = QPushButton(label)
            btn.setObjectName("nav_button")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, i=idx: self._switch_page(i))
            side.addWidget(btn)
            page, refresh_fn = builder()
            self.pages.addWidget(page)
            if refresh_fn:
                self._refresh_hooks[idx] = refresh_fn

        side.addStretch()

        logout_btn = QPushButton("Sign Out")
        logout_btn.setObjectName("logout_button")
        logout_btn.clicked.connect(self._logout)
        side.addWidget(logout_btn)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(26, 22, 26, 22)
        content_layout.addWidget(self.pages)

        root.addWidget(sidebar)
        root.addWidget(content, 1)

        self._switch_page(0)

    def _switch_page(self, index: int):
        self.pages.setCurrentIndex(index)
        hook = self._refresh_hooks.get(index)
        if hook:
            hook()

    def _logout(self):
        self.api_client.clear_session()
        self.close()
        self.on_logout()

    def _page_shell(self, title: str, subtitle: str) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        h = QLabel(title)
        h.setObjectName("page_title")
        s = QLabel(subtitle)
        s.setObjectName("muted")
        s.setWordWrap(True)
        layout.addWidget(h)
        layout.addWidget(s)
        return page, layout

    # ==================================================
    # ADMIN PAGES (Platform Admin handles all businesses)
    # ==================================================

    def _page_admin_overview(self):
        page, layout = self._page_shell(
            "Platform Overview",
            "Admin-only overview across all businesses registered on HelixCommerce.",
        )
        grid = QHBoxLayout()
        for key, label in [
            ("total_businesses", "Businesses"),
            ("active_businesses", "Active"),
            ("suspended_businesses", "Suspended"),
            ("total_users", "Users"),
            ("total_products", "Products"),
            ("total_orders", "Orders"),
        ]:
            card, val = stat_card(label)
            self.stat_labels[f"admin_{key}"] = val
            grid.addWidget(card)
        layout.addLayout(grid)

        btn = QPushButton("Refresh Overview")
        btn.clicked.connect(self._load_admin_overview)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return page, self._load_admin_overview

    def _load_admin_overview(self):
        try:
            data = self.api_client.admin_overview()
            for key, value in data.items():
                lbl = self.stat_labels.get(f"admin_{key}")
                if lbl:
                    lbl.setText(str(value))
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_admin_businesses(self):
        page, layout = self._page_shell(
            "Businesses Management",
            "Create, edit, suspend, or remove businesses. Only the platform admin has access to this screen.",
        )
        self.admin_biz_table = QTableWidget(0, 7)
        self.admin_biz_table.setHorizontalHeaderLabels(
            ["ID", "Name", "Slug", "Industry", "Status", "Products", "Orders"]
        )
        self.admin_biz_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.admin_biz_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.admin_biz_table.horizontalHeader().setStretchLastSection(True)
        self.admin_biz_table.itemSelectionChanged.connect(self._select_admin_business)
        layout.addWidget(self.admin_biz_table, 1)

        form = QFormLayout()
        self.ab_name = QLineEdit()
        self.ab_industry = QLineEdit()
        self.ab_currency = QLineEdit("PKR")
        self.ab_tone = QLineEdit("friendly and professional")
        self.ab_status = QComboBox()
        self.ab_status.addItems(["active", "suspended"])
        self.ab_desc = QLineEdit()
        self.ab_owner_name = QLineEdit()
        self.ab_owner_email = QLineEdit()
        self.ab_owner_pass = QLineEdit()
        self.ab_owner_pass.setEchoMode(QLineEdit.EchoMode.Password)

        form.addRow("Name *", self.ab_name)
        form.addRow("Industry *", self.ab_industry)
        form.addRow("Description", self.ab_desc)
        form.addRow("Currency", self.ab_currency)
        form.addRow("AI Tone", self.ab_tone)
        form.addRow("Status", self.ab_status)
        form.addRow("Owner Name (on create)", self.ab_owner_name)
        form.addRow("Owner Email (on create)", self.ab_owner_email)
        form.addRow("Owner Password (on create)", self.ab_owner_pass)
        layout.addLayout(form)

        row = QHBoxLayout()
        for label, cb, prop in [
            ("Create Business", self._admin_create_business, None),
            ("Update Selected", self._admin_update_business, None),
            ("Delete Selected", self._admin_delete_business, "danger"),
            ("Refresh", self._load_admin_businesses, "secondary"),
        ]:
            b = QPushButton(label)
            if prop:
                b.setProperty(prop, True)
            b.clicked.connect(cb)
            row.addWidget(b)
        layout.addLayout(row)
        return page, self._load_admin_businesses

    def _load_admin_businesses(self):
        try:
            self._admin_businesses_cache = self.api_client.admin_list_businesses()
            self.admin_biz_table.setRowCount(len(self._admin_businesses_cache))
            for r, b in enumerate(self._admin_businesses_cache):
                counts = b.get("counts", {})
                vals = [
                    b["id"],
                    b["name"],
                    b.get("slug") or "",
                    b.get("industry") or "",
                    b.get("status") or "active",
                    counts.get("products", 0),
                    counts.get("orders", 0),
                ]
                for c, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    if c == 0:
                        item.setData(Qt.ItemDataRole.UserRole, b)
                    self.admin_biz_table.setItem(r, c, item)
            self.admin_biz_table.resizeColumnsToContents()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _select_admin_business(self):
        items = self.admin_biz_table.selectedItems()
        if not items:
            self.selected_admin_biz_id = None
            return
        b = self.admin_biz_table.item(items[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        self.selected_admin_biz_id = b["id"]
        self.ab_name.setText(b.get("name") or "")
        self.ab_industry.setText(b.get("industry") or "")
        self.ab_desc.setText(b.get("description") or "")
        self.ab_currency.setText(b.get("currency") or "PKR")
        self.ab_tone.setText(b.get("tone") or "friendly and professional")
        self.ab_status.setCurrentText(b.get("status") or "active")

    def _admin_create_business(self):
        payload = {
            "name": self.ab_name.text().strip(),
            "industry": self.ab_industry.text().strip(),
            "description": self.ab_desc.text().strip() or None,
            "currency": self.ab_currency.text().strip() or "PKR",
            "tone": self.ab_tone.text().strip() or "friendly and professional",
            "status": self.ab_status.currentText(),
        }
        if self.ab_owner_email.text().strip():
            payload["owner_full_name"] = self.ab_owner_name.text().strip()
            payload["owner_email"] = self.ab_owner_email.text().strip()
            payload["owner_password"] = self.ab_owner_pass.text()
        try:
            self.api_client.admin_create_business(payload)
            QMessageBox.information(self, "Created", "Business created successfully.")
            self.ab_owner_name.clear()
            self.ab_owner_email.clear()
            self.ab_owner_pass.clear()
            self._load_admin_businesses()
        except Exception as err:
            QMessageBox.critical(self, "Create Error", api_error_text(err))

    def _admin_update_business(self):
        if not self.selected_admin_biz_id:
            QMessageBox.warning(self, "Select Business", "Select a business row first.")
            return
        payload = {
            "name": self.ab_name.text().strip(),
            "industry": self.ab_industry.text().strip(),
            "description": self.ab_desc.text().strip() or None,
            "currency": self.ab_currency.text().strip() or "PKR",
            "tone": self.ab_tone.text().strip() or "friendly and professional",
            "status": self.ab_status.currentText(),
        }
        try:
            self.api_client.admin_update_business(self.selected_admin_biz_id, payload)
            QMessageBox.information(self, "Updated", "Business updated successfully.")
            self._load_admin_businesses()
        except Exception as err:
            QMessageBox.critical(self, "Update Error", api_error_text(err))

    def _admin_delete_business(self):
        if not self.selected_admin_biz_id:
            QMessageBox.warning(self, "Select Business", "Select a business row first.")
            return
        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete business ID {self.selected_admin_biz_id} and ALL its products, KB, orders, and users?",
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        try:
            self.api_client.admin_delete_business(self.selected_admin_biz_id)
            self.selected_admin_biz_id = None
            self._load_admin_businesses()
        except Exception as err:
            QMessageBox.critical(self, "Delete Error", api_error_text(err))

    def _page_admin_inspector(self):
        page, layout = self._page_shell(
            "Manage Business Data (Admin Only)",
            "Explicitly select a business to inspect or manage its products, knowledge base, orders, and AI agents.",
        )
        top = QHBoxLayout()
        top.addWidget(QLabel("Select Business:"))
        self.inspector_selector = QComboBox()
        self.inspector_selector.currentIndexChanged.connect(self._load_inspector_data)
        top.addWidget(self.inspector_selector, 1)
        layout.addLayout(top)

        tabs = QTabWidget()

        # Products tab
        ptab = QWidget()
        pl = QVBoxLayout(ptab)
        self.ins_prod_table = QTableWidget(0, 5)
        self.ins_prod_table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Price", "Stock"])
        self.ins_prod_table.horizontalHeader().setStretchLastSection(True)
        pl.addWidget(self.ins_prod_table)
        tabs.addTab(ptab, "Products")

        # KB tab
        ktab = QWidget()
        kl = QVBoxLayout(ktab)
        self.ins_kb_table = QTableWidget(0, 4)
        self.ins_kb_table.setHorizontalHeaderLabels(["ID", "Title", "Category", "Content"])
        self.ins_kb_table.horizontalHeader().setStretchLastSection(True)
        kl.addWidget(self.ins_kb_table)
        tabs.addTab(ktab, "Knowledge Base")

        # Orders tab
        otab = QWidget()
        ol = QVBoxLayout(otab)
        self.ins_ord_table = QTableWidget(0, 5)
        self.ins_ord_table.setHorizontalHeaderLabels(["ID", "Order #", "Customer", "Status", "Total"])
        self.ins_ord_table.horizontalHeader().setStretchLastSection(True)
        ol.addWidget(self.ins_ord_table)
        tabs.addTab(otab, "Orders")

        # Agents tab
        atab = QWidget()
        al = QVBoxLayout(atab)
        self.ins_agent_checks: dict[str, QCheckBox] = {}
        for name in ("sales", "support"):
            cb = QCheckBox(f"Enable {name.title()} Agent")
            cb.toggled.connect(lambda checked, n=name: self._toggle_admin_agent(n, checked))
            self.ins_agent_checks[name] = cb
            al.addWidget(cb)
        al.addStretch()
        tabs.addTab(atab, "AI Agents")

        layout.addWidget(tabs, 1)

        def refresh():
            try:
                businesses = self.api_client.admin_list_businesses()
                self.inspector_selector.blockSignals(True)
                self.inspector_selector.clear()
                for b in businesses:
                    self.inspector_selector.addItem(f"{b['name']} (ID: {b['id']})", b["id"])
                self.inspector_selector.blockSignals(False)
                self._load_inspector_data()
            except Exception as err:
                QMessageBox.critical(self, "Error", api_error_text(err))

        return page, refresh

    def _load_inspector_data(self):
        biz_id = self.inspector_selector.currentData()
        if biz_id is None:
            return
        try:
            prods = self.api_client.admin_list_products(biz_id)
            self.ins_prod_table.setRowCount(len(prods))
            for r, p in enumerate(prods):
                for c, v in enumerate([p["id"], p["name"], p.get("category") or "", p["price"], p["stock_quantity"]]):
                    self.ins_prod_table.setItem(r, c, QTableWidgetItem(str(v)))

            docs = self.api_client.admin_list_kb(biz_id)
            self.ins_kb_table.setRowCount(len(docs))
            for r, d in enumerate(docs):
                for c, v in enumerate([d["id"], d["title"], d["category"], d["content"]]):
                    self.ins_kb_table.setItem(r, c, QTableWidgetItem(str(v)))

            orders = self.api_client.admin_list_orders(biz_id)
            self.ins_ord_table.setRowCount(len(orders))
            for r, o in enumerate(orders):
                for c, v in enumerate([o["id"], o["order_number"], o["customer_name"], o["status"], o["total_amount"]]):
                    self.ins_ord_table.setItem(r, c, QTableWidgetItem(str(v)))

            agents = self.api_client.admin_list_agents(biz_id).get("agents", {})
            for name, cb in self.ins_agent_checks.items():
                cb.blockSignals(True)
                cb.setChecked(bool(agents.get(name, {}).get("enabled", True)))
                cb.blockSignals(False)
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _toggle_admin_agent(self, agent_name: str, enabled: bool):
        biz_id = self.inspector_selector.currentData()
        if biz_id is None:
            return
        try:
            self.api_client.admin_update_agent(biz_id, agent_name, enabled)
        except Exception as err:
            QMessageBox.critical(self, "Agent Error", api_error_text(err))

    def _page_admin_users(self):
        page, layout = self._page_shell("Platform Users", "All admin, owner, and staff accounts across HelixCommerce.")
        self.users_table = QTableWidget(0, 6)
        self.users_table.setHorizontalHeaderLabels(["ID", "Full Name", "Email", "Role", "Business", "Active"])
        self.users_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.users_table, 1)

        def refresh():
            try:
                users = self.api_client.admin_list_users()
                self.users_table.setRowCount(len(users))
                for r, u in enumerate(users):
                    vals = [
                        u["id"],
                        u["full_name"],
                        u["email"],
                        u["role"],
                        u.get("business_name") or "Platform (All)",
                        "Yes" if u.get("is_active", True) else "No",
                    ]
                    for c, v in enumerate(vals):
                        self.users_table.setItem(r, c, QTableWidgetItem(str(v)))
                self.users_table.resizeColumnsToContents()
            except Exception as err:
                QMessageBox.critical(self, "Error", api_error_text(err))

        return page, refresh

    def _page_admin_chat_tester(self):
        page, layout = self._page_shell(
            "Test Storefront Chat (Business Grounding Check)",
            "Compare how agents answer differently for each store using its own catalog, policies, tone, and orders.",
        )
        top = QHBoxLayout()
        top.addWidget(QLabel("Store:"))
        self.admin_chat_biz = QComboBox()
        top.addWidget(self.admin_chat_biz, 1)
        layout.addLayout(top)

        self.admin_chat_query = QLineEdit()
        self.admin_chat_query.setPlaceholderText("Ask about shipping, products, or order ORD-1001...")
        self.admin_chat_name = QLineEdit()
        self.admin_chat_name.setPlaceholderText("Optional customer name (for order tracking verification)")
        send_btn = QPushButton("Send Test Message")
        self.admin_chat_out = QTextEdit()
        self.admin_chat_out.setReadOnly(True)

        def send():
            slug = self.admin_chat_biz.currentData()
            if not slug:
                return
            try:
                res = self.api_client.storefront_chat(
                    slug,
                    self.admin_chat_query.text().strip(),
                    self.admin_chat_name.text().strip() or None,
                )
                r = res.get("response", {})
                self.admin_chat_out.setPlainText(
                    f"Store: {res.get('store_name')}\n"
                    f"Agent: {r.get('agent', '-')}\n"
                    f"Status: {r.get('status', '-')}\n"
                    f"Mode: {r.get('generation_mode', '-')}\n\n"
                    f"{r.get('answer') or r.get('message', '')}"
                )
            except Exception as err:
                self.admin_chat_out.setPlainText(f"Error: {api_error_text(err)}")

        send_btn.clicked.connect(send)
        layout.addWidget(self.admin_chat_query)
        layout.addWidget(self.admin_chat_name)
        layout.addWidget(send_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.admin_chat_out, 1)

        def refresh():
            try:
                businesses = self.api_client.admin_list_businesses()
                self.admin_chat_biz.clear()
                for b in businesses:
                    self.admin_chat_biz.addItem(f"{b['name']} (/shop/{b.get('slug')})", b.get("slug") or str(b["id"]))
            except Exception as err:
                QMessageBox.critical(self, "Error", api_error_text(err))

        return page, refresh

    # ==================================================
    # BUSINESS PAGES (Strictly locked to own business_id)
    # ==================================================

    def _page_merchant_dashboard(self):
        page, layout = self._page_shell(
            f"{self.user.get('business_name', 'My Store')} Dashboard",
            "Locked strictly to your business account. No other store's data is accessible from this workspace.",
        )
        grid = QHBoxLayout()
        for key, label in [
            ("products", "Products"),
            ("kb", "Knowledge Articles"),
            ("orders", "Orders"),
        ]:
            card, val = stat_card(label)
            self.stat_labels[f"m_{key}"] = val
            grid.addWidget(card)
        layout.addLayout(grid)

        self.store_link_label = QLabel("")
        self.store_link_label.setStyleSheet("font-size: 13px; color: #702F3D; font-weight: 700;")
        self.store_link_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.store_link_label)

        btn = QPushButton("Refresh")
        btn.clicked.connect(self._load_merchant_dashboard)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return page, self._load_merchant_dashboard

    def _load_merchant_dashboard(self):
        try:
            biz = self.api_client.get_my_business()
            prods = self.api_client.get_products()
            kb = self.api_client.get_knowledge_articles()
            orders = self.api_client.get_orders()
            self.stat_labels["m_products"].setText(str(len(prods)))
            self.stat_labels["m_kb"].setText(str(len(kb)))
            self.stat_labels["m_orders"].setText(str(len(orders)))
            self.store_link_label.setText(
                f"Public Customer Storefront: {self.api_client.base_url}/shop/{biz.get('slug') or biz['id']}"
            )
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_merchant_profile(self):
        page, layout = self._page_shell(
            "My Store Profile & AI Tone",
            "Changes here immediately ground your Sales and Customer Support agents to your business.",
        )
        form = QFormLayout()
        self.mp_name = QLineEdit()
        self.mp_industry = QLineEdit()
        self.mp_desc = QTextEdit()
        self.mp_desc.setMaximumHeight(90)
        self.mp_currency = QLineEdit()
        self.mp_timezone = QLineEdit()
        self.mp_website = QLineEdit()
        self.mp_tone = QLineEdit()
        form.addRow("Business Name", self.mp_name)
        form.addRow("Industry", self.mp_industry)
        form.addRow("Description", self.mp_desc)
        form.addRow("Currency", self.mp_currency)
        form.addRow("Timezone", self.mp_timezone)
        form.addRow("Website", self.mp_website)
        form.addRow("AI Assistant Tone", self.mp_tone)
        layout.addLayout(form)

        save_btn = QPushButton("Save Store Profile")
        save_btn.clicked.connect(self._save_merchant_profile)
        layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()
        return page, self._load_merchant_profile

    def _load_merchant_profile(self):
        try:
            biz = self.api_client.get_my_business()
            self._my_biz_id = biz["id"]
            self.mp_name.setText(biz.get("name") or "")
            self.mp_industry.setText(biz.get("industry") or "")
            self.mp_desc.setPlainText(biz.get("description") or "")
            self.mp_currency.setText(biz.get("currency") or "PKR")
            self.mp_timezone.setText(biz.get("timezone") or "Asia/Karachi")
            self.mp_website.setText(biz.get("website") or "")
            self.mp_tone.setText(biz.get("tone") or "friendly and professional")
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _save_merchant_profile(self):
        try:
            self.api_client.update_my_business(
                self._my_biz_id,
                {
                    "name": self.mp_name.text().strip(),
                    "industry": self.mp_industry.text().strip(),
                    "description": self.mp_desc.toPlainText().strip() or None,
                    "currency": self.mp_currency.text().strip() or "PKR",
                    "timezone": self.mp_timezone.text().strip() or "Asia/Karachi",
                    "website": self.mp_website.text().strip() or None,
                    "tone": self.mp_tone.text().strip() or "friendly and professional",
                },
            )
            QMessageBox.information(self, "Saved", "Store profile updated!")
        except Exception as err:
            QMessageBox.critical(self, "Save Error", api_error_text(err))

    def _page_merchant_products(self):
        page, layout = self._page_shell(
            "Products & Inventory",
            "Manage products for your store via the authenticated FastAPI backend.",
        )
        self.m_prod_table = QTableWidget(0, 6)
        self.m_prod_table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Price", "Stock", "Description"])
        self.m_prod_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.m_prod_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.m_prod_table.horizontalHeader().setStretchLastSection(True)
        self.m_prod_table.itemSelectionChanged.connect(self._select_merchant_product)
        layout.addWidget(self.m_prod_table, 1)

        form = QFormLayout()
        self.p_name = QLineEdit()
        self.p_cat = QLineEdit()
        self.p_desc = QLineEdit()
        self.p_price = QDoubleSpinBox()
        self.p_price.setRange(0.01, 999999999)
        self.p_price.setDecimals(2)
        self.p_stock = QSpinBox()
        self.p_stock.setRange(0, 999999999)
        form.addRow("Name *", self.p_name)
        form.addRow("Category", self.p_cat)
        form.addRow("Description", self.p_desc)
        form.addRow("Price *", self.p_price)
        form.addRow("Stock *", self.p_stock)
        layout.addLayout(form)

        row = QHBoxLayout()
        for label, cb, prop in [
            ("Add", self._m_add_product, None),
            ("Update", self._m_update_product, None),
            ("Delete", self._m_delete_product, "danger"),
            ("Refresh", self._load_merchant_products, "secondary"),
        ]:
            b = QPushButton(label)
            if prop:
                b.setProperty(prop, True)
            b.clicked.connect(cb)
            row.addWidget(b)
        layout.addLayout(row)
        return page, self._load_merchant_products

    def _load_merchant_products(self):
        try:
            products = self.api_client.get_products()
            self.m_prod_table.setRowCount(len(products))
            for r, p in enumerate(products):
                vals = [p["id"], p["name"], p.get("category") or "", p["price"], p["stock_quantity"], p.get("description") or ""]
                for c, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    if c == 0:
                        item.setData(Qt.ItemDataRole.UserRole, p)
                    self.m_prod_table.setItem(r, c, item)
            self.m_prod_table.resizeColumnsToContents()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _select_merchant_product(self):
        items = self.m_prod_table.selectedItems()
        if not items:
            self.selected_product_id = None
            return
        p = self.m_prod_table.item(items[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        self.selected_product_id = p["id"]
        self.p_name.setText(p.get("name") or "")
        self.p_cat.setText(p.get("category") or "")
        self.p_desc.setText(p.get("description") or "")
        self.p_price.setValue(float(p.get("price") or 0))
        self.p_stock.setValue(int(p.get("stock_quantity") or 0))

    def _product_payload(self) -> dict:
        return {
            "name": self.p_name.text().strip(),
            "category": self.p_cat.text().strip() or None,
            "description": self.p_desc.text().strip() or None,
            "price": float(self.p_price.value()),
            "stock_quantity": int(self.p_stock.value()),
        }

    def _m_add_product(self):
        try:
            self.api_client.create_product(self._product_payload())
            self._load_merchant_products()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_update_product(self):
        if not self.selected_product_id:
            return
        try:
            self.api_client.update_product(self.selected_product_id, self._product_payload())
            self._load_merchant_products()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_delete_product(self):
        if not self.selected_product_id:
            return
        try:
            self.api_client.delete_product(self.selected_product_id)
            self.selected_product_id = None
            self._load_merchant_products()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_merchant_kb(self):
        page, layout = self._page_shell(
            "Knowledge Base (Auto-Synced Embeddings)",
            "Every add/update/delete goes through FastAPI so semantic embeddings stay in sync automatically.",
        )
        self.m_kb_table = QTableWidget(0, 4)
        self.m_kb_table.setHorizontalHeaderLabels(["ID", "Title", "Category", "Content"])
        self.m_kb_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.m_kb_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.m_kb_table.horizontalHeader().setStretchLastSection(True)
        self.m_kb_table.itemSelectionChanged.connect(self._select_merchant_kb)
        layout.addWidget(self.m_kb_table, 1)

        form = QFormLayout()
        self.kb_title = QLineEdit()
        self.kb_cat = QLineEdit()
        self.kb_content = QTextEdit()
        self.kb_content.setMaximumHeight(90)
        form.addRow("Title *", self.kb_title)
        form.addRow("Category *", self.kb_cat)
        form.addRow("Content *", self.kb_content)
        layout.addLayout(form)

        row = QHBoxLayout()
        for label, cb, prop in [
            ("Add Article", self._m_add_kb, None),
            ("Update Selected", self._m_update_kb, None),
            ("Delete Selected", self._m_delete_kb, "danger"),
            ("Refresh", self._load_merchant_kb, "secondary"),
        ]:
            b = QPushButton(label)
            if prop:
                b.setProperty(prop, True)
            b.clicked.connect(cb)
            row.addWidget(b)
        layout.addLayout(row)
        return page, self._load_merchant_kb

    def _load_merchant_kb(self):
        try:
            docs = self.api_client.get_knowledge_articles()
            self.m_kb_table.setRowCount(len(docs))
            for r, d in enumerate(docs):
                vals = [d["id"], d["title"], d["category"], d["content"]]
                for c, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    if c == 0:
                        item.setData(Qt.ItemDataRole.UserRole, d)
                    self.m_kb_table.setItem(r, c, item)
            self.m_kb_table.resizeColumnsToContents()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _select_merchant_kb(self):
        items = self.m_kb_table.selectedItems()
        if not items:
            self.selected_kb_id = None
            return
        d = self.m_kb_table.item(items[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        self.selected_kb_id = d["id"]
        self.kb_title.setText(d["title"])
        self.kb_cat.setText(d["category"])
        self.kb_content.setPlainText(d["content"])

    def _kb_payload(self) -> dict:
        return {
            "title": self.kb_title.text().strip(),
            "category": self.kb_cat.text().strip(),
            "content": self.kb_content.toPlainText().strip(),
        }

    def _m_add_kb(self):
        try:
            self.api_client.create_knowledge_article(self._kb_payload())
            self._load_merchant_kb()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_update_kb(self):
        if not self.selected_kb_id:
            return
        try:
            self.api_client.update_knowledge_article(self.selected_kb_id, self._kb_payload())
            self._load_merchant_kb()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_delete_kb(self):
        if not self.selected_kb_id:
            return
        try:
            self.api_client.delete_knowledge_article(self.selected_kb_id)
            self.selected_kb_id = None
            self._load_merchant_kb()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_merchant_orders(self):
        page, layout = self._page_shell(
            "Orders",
            "Customer order lookup requires BOTH order number and customer name to match.",
        )
        self.m_ord_table = QTableWidget(0, 5)
        self.m_ord_table.setHorizontalHeaderLabels(["ID", "Order #", "Customer Name", "Status", "Total"])
        self.m_ord_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.m_ord_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.m_ord_table.horizontalHeader().setStretchLastSection(True)
        self.m_ord_table.itemSelectionChanged.connect(self._select_merchant_order)
        layout.addWidget(self.m_ord_table, 1)

        form = QFormLayout()
        self.o_num = QLineEdit()
        self.o_cust = QLineEdit()
        self.o_status = QComboBox()
        self.o_status.addItems(["pending", "processing", "shipped", "delivered", "cancelled"])
        self.o_total = QDoubleSpinBox()
        self.o_total.setRange(0.01, 999999999)
        form.addRow("Order Number *", self.o_num)
        form.addRow("Customer Name *", self.o_cust)
        form.addRow("Status", self.o_status)
        form.addRow("Total Amount *", self.o_total)
        layout.addLayout(form)

        row = QHBoxLayout()
        for label, cb, prop in [
            ("Add Order", self._m_add_order, None),
            ("Update Selected", self._m_update_order, None),
            ("Delete Selected", self._m_delete_order, "danger"),
            ("Refresh", self._load_merchant_orders, "secondary"),
        ]:
            b = QPushButton(label)
            if prop:
                b.setProperty(prop, True)
            b.clicked.connect(cb)
            row.addWidget(b)
        layout.addLayout(row)
        return page, self._load_merchant_orders

    def _load_merchant_orders(self):
        try:
            orders = self.api_client.get_orders()
            self.m_ord_table.setRowCount(len(orders))
            for r, o in enumerate(orders):
                vals = [o["id"], o["order_number"], o["customer_name"], o["status"], o["total_amount"]]
                for c, v in enumerate(vals):
                    item = QTableWidgetItem(str(v))
                    if c == 0:
                        item.setData(Qt.ItemDataRole.UserRole, o)
                    self.m_ord_table.setItem(r, c, item)
            self.m_ord_table.resizeColumnsToContents()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _select_merchant_order(self):
        items = self.m_ord_table.selectedItems()
        if not items:
            self.selected_order_id = None
            return
        o = self.m_ord_table.item(items[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        self.selected_order_id = o["id"]
        self.o_num.setText(o["order_number"])
        self.o_cust.setText(o["customer_name"])
        self.o_status.setCurrentText(o["status"])
        self.o_total.setValue(float(o["total_amount"]))

    def _m_add_order(self):
        try:
            self.api_client.create_order(
                {
                    "order_number": self.o_num.text().strip(),
                    "customer_name": self.o_cust.text().strip(),
                    "status": self.o_status.currentText(),
                    "total_amount": float(self.o_total.value()),
                }
            )
            self._load_merchant_orders()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_update_order(self):
        if not self.selected_order_id:
            return
        try:
            self.api_client.update_order(
                self.selected_order_id,
                {
                    "customer_name": self.o_cust.text().strip(),
                    "status": self.o_status.currentText(),
                    "total_amount": float(self.o_total.value()),
                },
            )
            self._load_merchant_orders()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _m_delete_order(self):
        if not self.selected_order_id:
            return
        try:
            self.api_client.delete_order(self.selected_order_id)
            self.selected_order_id = None
            self._load_merchant_orders()
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_merchant_agents(self):
        page, layout = self._page_shell(
            "Agent Management",
            "Enable or disable your store's AI agents. Disabled agents immediately stop responding on the storefront and API.",
        )
        self.m_agent_checks: dict[str, QCheckBox] = {}
        for name, desc in [
            ("sales", "Sales Agent — Grounded product discovery & recommendations"),
            ("support", "Customer Support Agent — Policy RAG & verified order tracking"),
        ]:
            cb = QCheckBox(desc)
            cb.toggled.connect(lambda checked, n=name: self._toggle_merchant_agent(n, checked))
            self.m_agent_checks[name] = cb
            layout.addWidget(cb)
        layout.addStretch()

        def refresh():
            try:
                agents = self.api_client.get_agents().get("agents", {})
                for name, cb in self.m_agent_checks.items():
                    cb.blockSignals(True)
                    cb.setChecked(bool(agents.get(name, {}).get("enabled", True)))
                    cb.blockSignals(False)
            except Exception as err:
                QMessageBox.warning(self, "Agent Settings", api_error_text(err))

        return page, refresh

    def _toggle_merchant_agent(self, agent_name: str, enabled: bool):
        try:
            self.api_client.update_agent(agent_name, enabled)
        except Exception as err:
            QMessageBox.critical(self, "Error", api_error_text(err))

    def _page_merchant_sales(self):
        page, layout = self._page_shell(
            "Sales Agent (Grounded to Your Store)",
            "Test product recommendations grounded strictly in your store's live catalog.",
        )
        self.sales_in = QLineEdit()
        self.sales_in.setPlaceholderText("e.g., What is the price of leather tote?")
        btn = QPushButton("Ask Sales Agent")
        self.sales_out = QTextEdit()
        self.sales_out.setReadOnly(True)

        def run():
            try:
                res = self.api_client.get_sales_recommendations(self.sales_in.text().strip())
                self.sales_out.setPlainText(
                    f"Store: {res.get('business_name', '-')}\n"
                    f"Mode: {res.get('generation_mode', '-')}\n"
                    f"Status: {res.get('status', '-')}\n\n"
                    f"{res.get('answer') or res.get('message', '')}"
                )
            except Exception as err:
                self.sales_out.setPlainText(f"Error: {api_error_text(err)}")

        btn.clicked.connect(run)
        layout.addWidget(self.sales_in)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.sales_out, 1)
        return page, None

    def _page_merchant_support(self):
        page, layout = self._page_shell(
            "Customer Support Agent (Grounded + Verified Orders)",
            "Test policy answers from your knowledge base or verify order tracking using order number + customer name.",
        )
        self.sup_in = QLineEdit()
        self.sup_in.setPlaceholderText("e.g., What is your shipping policy? or Track order ORD-1001")
        self.sup_name = QLineEdit()
        self.sup_name.setPlaceholderText("Customer full name (required for order tracking)")
        btn = QPushButton("Ask Support Agent")
        self.sup_out = QTextEdit()
        self.sup_out.setReadOnly(True)

        def run():
            try:
                res = self.api_client.get_service_response(
                    self.sup_in.text().strip(),
                    self.sup_name.text().strip() or None,
                )
                inner = res.get("result", res)
                sources = ", ".join(s.get("title", "") for s in inner.get("sources", []))
                self.sup_out.setPlainText(
                    f"Store: {inner.get('business_name', '-')}\n"
                    f"Intent: {res.get('intent', '-')}\n"
                    f"Confidence: {inner.get('confidence', '-')}\n"
                    f"Mode: {inner.get('generation_mode', '-')}\n"
                    + (f"Sources: {sources}\n" if sources else "")
                    + f"\n{inner.get('answer') or inner.get('message', '')}"
                )
            except Exception as err:
                self.sup_out.setPlainText(f"Error: {api_error_text(err)}")

        btn.clicked.connect(run)
        layout.addWidget(self.sup_in)
        layout.addWidget(self.sup_name)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.sup_out, 1)
        return page, None

    def _page_roadmap(self):
        page, layout = self._page_shell(
            "FYP-II Planned Modules (Remaining 60%)",
            "These modules are intentionally scheduled for Feb–Apr 2027 per the FYP proposal.",
        )
        info = QLabel(
            "• Cart Recovery Agent & APScheduler follow-up jobs\n"
            "• Lead & Booking Agent and lead pipeline dashboard\n"
            "• Trust & Action Guardian rule engine, approval queue & full audit trail\n"
            "• Trigger-Condition-Action Workflow Engine\n"
            "• Analytics charts, performance KPIs & usability evaluation\n"
        )
        info.setObjectName("card")
        info.setWordWrap(True)
        layout.addWidget(info)
        layout.addStretch()
        return page, None


def main():
    app = QApplication(sys.argv)
    api_client = HelixAPIClient()
    state = {"window": None}

    def show_login():
        dialog = LoginWindow(api_client)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            window = HelixCommerceWindow(api_client, on_logout=show_login)
            state["window"] = window
            window.show()
        else:
            app.quit()

    show_login()
    if state["window"] is not None:
        sys.exit(app.exec())


if __name__ == "__main__":
    main()
