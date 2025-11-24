import os

def replace_imports(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = content
        new_content = new_content.replace('from logic.utils.stability', 'from utils.stability')
        new_content = new_content.replace('from settings.x_config', 'from config.loader')
        new_content = new_content.replace('from logic.tfas', 'from logic.x_pipeline.tfas')
        new_content = new_content.replace('from artificial_intelligence', 'from logic.x_pipeline.deepseek')
        
        if content != new_content:
            print(f"Updating {filepath}")
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    paths = ['logic', 'core', 'risk', 'telegram_bot', 'diagnostics', 'start_aurora.py']
    for path in paths:
        if os.path.isfile(path):
            replace_imports(path)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                for file in files:
                    if file.endswith('.py'):
                        replace_imports(os.path.join(root, file))

if __name__ == "__main__":
    main()

