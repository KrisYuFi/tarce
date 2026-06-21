#!/usr/bin/env python3
"""
将 Chrome Trace Event JSON 合并到 trace_viewer.html 中，生成完全自包含的 HTML。
生成的 HTML 双击即用，无需再选择 JSON 文件。

Usage:
  python3 embed_trace.py trace_viewer.html my_trace.json           # → my_trace.html
  python3 embed_trace.py trace_viewer.html my_trace.json out.html  # → out.html
  python3 embed_trace.py trace_viewer.html /path/to/*.json         # 批量处理
"""

import sys
import json
import os
from pathlib import Path
from typing import Optional


def embed(html_path: str, json_path: str, output_path: Optional[str] = None) -> str:
    """Merge a JSON trace into an HTML viewer. Returns the output path."""
    if output_path is None:
        output_path = Path(json_path).with_suffix('.html').as_posix()

    print(f'  读取: {html_path} ...')
    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()

    print(f'  读取: {json_path} ...')
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Serialize compact JSON for minimal file size
    json_str = json.dumps(data, separators=(',', ':'), ensure_ascii=False)

    # Insert <script id="embedded-trace"> before the main <script> block.
    # The template ends with: ...</div></div><script>...main js...</script></body></html>
    placeholder = '</div>\n</div>\n<script>'
    embedded_block = (
        '</div>\n</div>\n'
        + '<script id="embedded-trace" type="application/json">\n'
        + json_str
        + '\n</script>\n'
        + '\n<script>'
    )
    if placeholder not in html:
        raise RuntimeError(f'HTML template missing expected closing structure')

    html = html.replace(placeholder, embedded_block)

    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    size_mb = len(html) / 1024 / 1024
    print(f'  → {output_path}  ({size_mb:.1f} MB)')
    return output_path


def main():
    args = sys.argv[1:]

    if len(args) < 2:
        print(__doc__)
        sys.exit(1)

    html_path = args[0]
    if not os.path.exists(html_path):
        print(f'❌ HTML 模板不存在: {html_path}')
        sys.exit(1)

    # Collect all JSON inputs (support glob expansion in shell, but also handle multiple files)
    json_inputs = args[1:]
    if len(json_inputs) == 2 and not json_inputs[1].endswith('.json'):
        # Explicit output path: embed_trace.py html json output
        json_inputs = [json_inputs[0]]
        output_override = json_inputs[1] if len(json_inputs) > 1 else None
        embed(html_path, json_inputs[0], args[2])
    else:
        for path in json_inputs:
            if not path.endswith('.json'):
                print(f'⚠️  跳过非 JSON 文件: {path}')
                continue
            if not os.path.exists(path):
                print(f'⚠️  文件不存在: {path}')
                continue
            embed(html_path, path)

    print('✅ 完成')


if __name__ == '__main__':
    main()
