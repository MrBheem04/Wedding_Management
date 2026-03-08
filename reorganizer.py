import os
import re

app_path = r'c:\Users\LENOVO\OneDrive\Desktop\anti gravity project\Wedding_Management\app.py'

with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Extract format_currency_short
currency_pattern = re.compile(r'def format_currency_short\(num\).*?return f"\{int\(num\):,\}"\n', re.DOTALL)
currency_match = currency_pattern.search(content)
if currency_match:
    currency_code = currency_match.group(0)
    content = content.replace(currency_code, '')
    # Insert after inject_notifications
    inject_pattern = re.compile(r'def inject_notifications\(\):.*?return dict\(unread_notifications_count=0\)\n', re.DOTALL)
    if inject_pattern.search(content):
        content = content.replace(inject_pattern.search(content).group(0), inject_pattern.search(content).group(0) + '\n' + currency_code)

# 2. Extract Admin Moderate Reviews Routes
admin_rev_pattern = re.compile(r'@app\.route\(\'/admin/moderate-reviews\'\).*?def review_action\(review_type, review_id, action\):.*?return redirect\(url_for\(\'moderate_reviews\'\)\)\n', re.DOTALL)
admin_rev_match = admin_rev_pattern.search(content)
if admin_rev_match:
    admin_rev_code = admin_rev_match.group(0)
    content = content.replace(admin_rev_code, '')
    # Insert at the end of Admin Routes (before # --- OWNER ROUTES ---)
    content = content.replace('# --- OWNER ROUTES ---', admin_rev_code + '\n# --- OWNER ROUTES ---')

# 3. Extract General User Routes (Notifications, Profile, Support)
notif_pattern = re.compile(r'@app\.route\(\'/notifications\'\).*?def read_all_notifications\(\):.*?return redirect\(url_for\(\'view_notifications\'\)\)\n', re.DOTALL)
notif_match = notif_pattern.search(content)
if notif_match:
    notif_code = notif_match.group(0)
    content = content.replace(notif_code, '')
    content = content.replace('# --- AUTH ROUTES ---', '# --- GENERAL USER ROUTES ---\n' + notif_code + '\n# --- AUTH ROUTES ---')

profile_pattern = re.compile(r'@app\.route\(\'/profile/edit\', methods=\[\'GET\', \'POST\'\]\).*?def edit_profile\(\):.*?return render_template\(\'shared/edit_profile\.html\'\)\n', re.DOTALL)
profile_match = profile_pattern.search(content)
if profile_match:
    profile_code = profile_match.group(0)
    content = content.replace(profile_code, '')
    content = content.replace('# --- AUTH ROUTES ---', profile_code + '\n# --- AUTH ROUTES ---')

support_pattern = re.compile(r'@app\.route\(\'/support\'\).*?def support_page\(\):.*?return render_template\(\'shared/support\.html\'\)\n', re.DOTALL)
support_match = support_pattern.search(content)
if support_match:
    support_code = support_match.group(0)
    content = content.replace(support_code, '')
    content = content.replace('# --- AUTH ROUTES ---', support_code + '\n# --- AUTH ROUTES ---')


with open(app_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Reorganization complete.")
