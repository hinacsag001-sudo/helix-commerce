# HelixCommerce — Color Scheme Guide (`color_scheme.md`)

> Single reference for changing the visual theme across **React Web** (Storefront, Store Directory, Login, Admin, Business dashboards), the **Favicon**, **HTML `theme-color`**, and the **PySide6 Desktop App**.

---

## 1. How to Change the Theme in Chat

Paste this prompt along with your new colors:

```text
Follow color_scheme.md to update the HelixCommerce theme across the React web app,
favicon, index.html, and PySide6 desktop app using these colors:

- Primary Accent:   <Name>   #XXXXXX
- Secondary Accent: <Name>   #XXXXXX
- Light Canvas:     <Name>   #XXXXXX
- Border / Soft:    <Name>   #XXXXXX
- Dark Ink / Frame: <Name>   #XXXXXX

Then rebuild web (`npm run build`), verify the desktop import, and confirm `/shop/` serves 200.
```

---

## 2. Current Active Palette

| Role | Color Name | Hex | Where It Is Used |
|---|---|---|---|
| **Primary Accent** | Royal Burgundy | `#702F3D` | Primary buttons, brand mark, prices, user chat bubbles, active sidebar item, KPI numbers, admin role badge, focus rings |
| **Secondary Accent** | Pistachio Green | `#A8B58A` | Active/in-stock badges, KPI top borders, order verification bar, source labels, hero glow, orbit rings, favicon accent |
| **Border / Soft** | Nut Beige | `#E8D8B9` | Card/table/input borders, dividers, secondary buttons, bot chat bubbles, sidebar inactive text, inactive tabs |
| **Light Canvas** | Soft Cream | `#F7F3E9` | Main page background, chat log canvas, form inputs, light text on dark/burgundy surfaces |
| **Dark Ink / Frame** | Olive Charcoal | `#45483A` | Headings, body text, sidebar background, footer background, browser `theme-color`, dark favicon stop |

### Derived Shades (Auto-calculated from the 5 Core Colors)

| CSS Variable | Current Hex | Purpose | How to Derive for a New Palette |
|---|---|---|---|
| `--surface` | `#FFFCF6` | Elevated card / panel background | Slightly lighter/brighter tint of **Light Canvas** |
| `--line` | `#E0D0B2` | Subtle hairline borders | Slightly darker **Border / Soft** |
| `--ink-muted` | `#666959` | Secondary labels & descriptions | Medium-muted tint of **Dark Ink** (keep readable contrast) |
| `--burgundy-dark` | `#58232F` | Hover state for primary buttons | ~15–20% darker **Primary Accent** |
| `--burgundy-soft` | `#F2E4E7` | Suspended / error banner background | Very light tint of **Primary Accent** |
| `--pistachio-soft` | `#E8EDE0` | Active / success pill background | Very light tint of **Secondary Accent** |
| `--pistachio-dark` | `#465432` | Text inside active / success pills | Deep high-contrast shade of **Secondary Accent** |
| `--beige-soft` | `#F2E8D5` | Table headers, bot bubbles, segmented track | Light tint between **Light Canvas** and **Border / Soft** |
| `--charcoal-deep` | `#32352A` | Sidebar hover background | ~20% darker **Dark Ink / Frame** |

---

## 3. Files That Must Be Updated

Every theme update should touch all **6** files below so Web and Desktop stay identical:

| # | File | What to Update |
|---|---|---|
| 1 | `web/src/index.css` | `:root` palette variables (`--pistachio`, `--beige`, `--cream`, `--burgundy`, `--charcoal`, derived shades, semantic aliases `--navy`, `--blue`, `--violet`, `--ink-muted`, `--surface`, `--line`) |
| 2 | `web/src/App.css` | Hero radial gradients, `.brand-mark` / `.helix-mark` / `.chat-icon` gradients, `rgba(...)` shadows and overlays |
| 3 | `web/src/Dashboard.css` | Directory & Auth radial gradients, button hover hexes (`#DCCAA6`, `#E9CFD5`), `rgba(...)` overlays, pill & banner colors |
| 4 | `web/index.html` | `<meta name="theme-color" content="#45483A" />` (set to **Dark Ink / Frame**) |
| 5 | `web/public/favicon.svg` | Linear gradient (`#702F3D` → `#45483A`) and ring strokes (`#F7F3E9`, `#E8D8B9`, `#A8B58A`) |
| 6 | `src/helixcommerce/desktop/main_window.py` | `APP_STYLESHEET` block + inline `setStyleSheet(...)` calls (`stat_card`, `LoginWindow` title, `login_status`, `reg_status`, `store_link_label`) |

*(No need to edit `src/helixcommerce/api/static/` manually — `npm run build` regenerates it from `web/`.)*

---

## 4. Contrast & Quality Rules

- **Text on Light Canvas / Surface** (`--charcoal` on `--cream` / `--surface`): maintain strong readability (WCAG AA `>= 4.5:1`).
- **Text on Primary Accent buttons** (`--cream` on `--burgundy`): ensure the button background is dark enough for light text (or switch button text to `--charcoal` if using a bright primary).
- **Success vs Error distinction:** keep **Secondary Accent** soft tint for `active` / `in stock` / success banners, and **Primary Accent** soft tint (or a warm red-brown if Primary is green/blue) for `suspended` / `error` / `delete`.
- **Keep both apps synchronized:** never update CSS variables without also updating `APP_STYLESHEET` in `main_window.py` and `favicon.svg`.

---

## 5. Rebuild & Verify Checklist

After updating all 6 files, run:

```powershell
# 1. Rebuild React frontend + copy new favicon into FastAPI static folder
Set-Location "E:\helix-commerce\web"
npm run build

# 2. Verify PySide6 desktop module imports cleanly
$env:PYTHONPATH = "E:\helix-commerce\src"
& "E:\helix-commerce\.venv\Scripts\python.exe" -c "import helixcommerce.desktop.main_window; print('Desktop import OK')"

# 3. Verify live server serves updated storefront & favicon
Invoke-WebRequest -Uri "http://127.0.0.1:8000/shop/" -UseBasicParsing | Select-Object StatusCode
Invoke-WebRequest -Uri "http://127.0.0.1:8000/shop/favicon.svg" -UseBasicParsing | Select-Object StatusCode
```

Finally, hard-refresh the browser (`Ctrl+Shift+R`) on `http://127.0.0.1:8000/shop/` and relaunch the PySide6 desktop app.
