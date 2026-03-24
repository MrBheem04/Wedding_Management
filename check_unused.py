import os
import glob
import re

base_dir = r"c:\Users\LENOVO\OneDrive\Desktop\anti gravity project\Wedding_Management"
templates_dir = os.path.join(base_dir, "templates")

html_files = []
for root, dirs, files in os.walk(templates_dir):
    for f in files:
        if f.endswith('.html'):
            rel_path = os.path.relpath(os.path.join(root, f), templates_dir)
            html_files.append(rel_path.replace('\\', '/'))

used_templates = set()

for root, dirs, files in os.walk(base_dir):
    if 'env' in root or 'venv' in root or '.git' in root or '__pycache__' in root:
        continue
    for f in files:
        if f.endswith('.py') or f.endswith('.html'):
            path = os.path.join(root, f)
            try:
                with open(path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    for ht in html_files:
                        # Direct match like 'admin/dashboard.html'
                        if f"'{ht}'" in content or f'"{ht}"' in content:
                            used_templates.add(ht)
                        ht_win = ht.replace('/', '\\')
                        if f"'{ht_win}'" in content or f'"{ht_win}"' in content:
                            used_templates.add(ht)
                        # Jinja includes/extends
                        if re.search(r"{%\s*(include|extends)\s+['\"]" + re.escape(ht) + r"['\"]\s*%}", content):
                            used_templates.add(ht)
            except Exception as e:
                pass

unused = set(html_files) - used_templates
with open("unused.txt", "w") as f:
    for u in sorted(list(unused)):
        f.write(f"templates/{u}\n")
print("Done writing to unused.txt")
