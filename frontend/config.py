# ── API Connection ─────────────────────────────────────────────
API_BASE_URL     = 'http://127.0.0.1:8000'
API_V1_URL       = f'{API_BASE_URL}/api/v1'
API_TIMEOUT_SEC  = 300

# ── Polling ────────────────────────────────────────────────────
POLL_INTERVAL_SEC = 2    # check job status every 2 seconds
POLL_MAX_ATTEMPTS = 90   # max 90 polls = 3 minute timeout

# ── File Upload Limits ─────────────────────────────────────────
MAX_FILE_SIZE_MB    = 10
ALLOWED_TYPES       = ['jpg', 'jpeg', 'png', 'webp']
ALLOWED_TYPES_LABEL = 'JPG, JPEG, PNG, WEBP'

# ── UI Settings ────────────────────────────────────────────────
APP_TITLE    = 'Virtual Try-On System'
APP_ICON     = '👗'
APP_SUBTITLE = 'AI-powered try-on with occasion suitability analysis'

# ── Occasions ──────────────────────────────────────────────────
OCCASIONS = {
    'casual':    '😊 Casual',
    'office':    '💼 Office',
    'interview': '🤝 Interview',
    'party':     '🎉 Party',
    'outdoor':   '🌿 Outdoor'
}
VALID_OCCASIONS = list(OCCASIONS.keys())

# ── Verdict Display ────────────────────────────────────────────
VERDICT_COLORS = {
    'SUITABLE':   '#12753A',   # green
    'ACCEPTABLE': '#B86000',   # orange
    'AVOID':      '#C23208'    # red
}
VERDICT_ICONS = {
    'SUITABLE':   '✅',
    'ACCEPTABLE': '⚠️',
    'AVOID':      '❌'
}
