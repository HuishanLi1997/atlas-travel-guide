#!/usr/bin/env python3
"""
数据库初始化脚本。
注意：本脚本仅创建表结构，不再插入模拟数据。
真实数据请运行 fetch_real_guides.py 从携程游记抓取。
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base


def init_schema():
    """Create all tables if they don't exist."""
    Base.metadata.create_all(bind=engine)
    print("数据库表结构已创建/更新。")
    print("如需填充真实数据，请运行: python3 fetch_real_guides.py")


if __name__ == "__main__":
    init_schema()
