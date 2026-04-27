#!/usr/bin/env python3
import os

path = r"C:\Users\曾金昌\Desktop\CAD建模"
files = os.listdir(path)
for f in files:
    print(repr(f))
    print(f"  Size: {os.path.getsize(os.path.join(path, f))} bytes")