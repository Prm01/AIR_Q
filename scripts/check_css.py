import re
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()
m = re.search(r'CSS = """.+?"""', content, re.DOTALL)
if m:
    css = m.group(0)
    css = css.replace('CSS = """', '').replace('"""', '', 1)
    print(f'CSS length: {len(css)}')
    print(f'Open braces: {css.count("{")}')
    print(f'Close braces: {css.count("}")}')
    print('Balanced' if css.count('{')==css.count('}') else 'UNBALANCED')
else:
    print('CSS block not found')
