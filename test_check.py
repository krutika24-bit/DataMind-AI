import sys, os
path = r"c:\Users\USER\.cline\data\workspaces\chat\DataMind-AI"
errors = []
count = 0
for root, dirs, files in os.walk(path):
    if 'venv' in root:
        continue
    dirs[:] = [d for d in dirs if d != 'venv']
    for fn in sorted(files):
        if not fn.endswith('.py'):
            continue
        full = os.path.join(root, fn)
        count += 1
        try:
            compile(open(full).read(), full, 'exec')
        except SyntaxError as e:
            errors.append((full, str(e)))

print(f'Checked {count} files')
if errors:
    print('ERRORS:')
    for f, e in errors:
        print(f'  {f}: {e}')
else:
    print('All files have valid syntax')