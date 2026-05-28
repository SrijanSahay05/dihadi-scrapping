SEARCH_URL = "https://www.justdial.com/{location}/{category}"

SELECTORS = {
    # Each business listing card  (div with role="none", class="resultbox")
    "listing_card": "div.resultbox",
    # Business name (span inside the h2 title anchor)
    "name": "span.resultbox_title_anchor",
    # Address line
    "address": "div.locatcity",
    # Phone number — already revealed in static HTML, no click needed
    "phone": "span.callcontent",
    # WhatsApp button — clicking opens a popup/new-tab with
    # https://web.whatsapp.com/send?phone=<number>&text=...
    "whatsapp_btn": "div.chatbtn",
    # Pagination: JustDial uses URL-based pages (/page-2, /page-3, …)
    # We check whether the next page URL returns any cards.
}

# Seconds to wait between card-level actions (uniform random in [min, max])
RATE_LIMIT = {"min_delay": 2.0, "max_delay": 4.0}

# Safety cap on pages fetched per run
MAX_PAGES = 50

# ms to wait for a WhatsApp popup to appear after clicking the button
WA_POPUP_TIMEOUT = 8_000

# ms to wait after page navigation before scraping
PAGE_SETTLE_MS = 4_000
