# -*- coding: utf-8 -*-
"""由 guofeng_studio_spec.py 生成 web/guofeng_spec.js（前端面板的数据源副本）。

用法（在包目录下）：
    python tools/gen_web_spec.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import guofeng_studio_spec as S  # noqa: E402

TARGET = os.path.join(ROOT, "web", "guofeng_spec.js")

HEADER = """// 本文件由 tools/gen_web_spec.py 自动生成，请勿手改。
// 数据源：guofeng_studio_spec.py（FIELDS / SECTIONS / INITIAL_OVERRIDES）

export const SPEC = %s;
"""


def main():
    spec = S.web_spec()
    text = HEADER % json.dumps(spec, ensure_ascii=False, indent=2)
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote %s (%d chars, %d fields, %d sections)"
          % (TARGET, len(text), len(spec["fields"]), len(spec["sections"])))


if __name__ == "__main__":
    main()