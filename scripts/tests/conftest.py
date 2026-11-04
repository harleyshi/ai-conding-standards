# ABOUTME: 本文件负责 pytest 的路径配置
# ABOUTME: 主要将 scripts 目录加入 sys.path，使测试可导入源码模块

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
