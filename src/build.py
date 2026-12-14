# -*- coding: utf-8 -*-
"""Static site generator for the redesigned dvyhun.pp.ua.
Run:  python3 src/build.py   (output is written to the repository root)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages import build_all

if __name__ == "__main__":
    build_all()
