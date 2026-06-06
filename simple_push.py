#!/usr/bin/env python3
"""Simple script to push code to GitHub"""
import os
import subprocess
import time

def run(cmd):
    """Run command and print output"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result.returncode

os.chdir(r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo\odoo-manager")

print("=" * 60)
print("PUSH CODE TO GITHUB")
print("=" * 60)

# Remove lock file if exists
lock_file = r".git\index.lock"
if os.path.exists(lock_file):
    os.remove(lock_file)
    print(f"✓ Removed {lock_file}")

# Check status
print("\n[1] Git status:")
run("git status --short")

# Add files
print("\n[2] Adding files...")
run("git add .")

# Commit
print("\n[3] Committing...")
run('git commit -m "feat: Add component import and sample products"')

# Push
print("\n[4] Pushing to GitHub...")
code = run("git push origin main --force")

print("\n" + "=" * 60)
if code == 0:
    print("✅ SUCCESS! Code pushed to GitHub")
    print("🔗 https://github.com/oasis-mobile/odoo-manager")
else:
    print("❌ Push failed. Check authentication.")
print("=" * 60)

input("\nPress Enter to exit...")
