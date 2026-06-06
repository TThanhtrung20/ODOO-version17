#!/usr/bin/env python3
"""
Script to force push code to GitHub
Handles stuck git processes and lock files
"""
import subprocess
import os
import time
import sys

def run_command(cmd, cwd=None, timeout=30):
    """Run command and return output"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=True
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        print(f"⚠️  Command timed out: {cmd}")
        return -1, "", "Timeout"
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return -1, "", str(e)

def kill_git_processes():
    """Kill all git processes"""
    print("[1/7] 🔪 Killing git processes...")
    run_command("taskkill /F /IM git.exe /T", timeout=5)
    run_command("taskkill /F /IM git-remote-https.exe /T", timeout=5)
    time.sleep(2)
    print("      ✓ Git processes killed")

def remove_lock_files(repo_path):
    """Remove git lock files"""
    print("[2/7] 🔓 Removing lock files...")
    lock_files = [
        os.path.join(repo_path, ".git", "index.lock"),
        os.path.join(repo_path, ".git", "HEAD.lock"),
    ]
    for lock_file in lock_files:
        if os.path.exists(lock_file):
            try:
                os.remove(lock_file)
                print(f"      ✓ Removed {os.path.basename(lock_file)}")
            except Exception as e:
                print(f"      ⚠️  Could not remove {lock_file}: {e}")

def clean_directories(repo_path):
    """Remove problematic directories"""
    print("[3/7] 🧹 Cleaning directories...")
    dirs_to_remove = [
        os.path.join(repo_path, "addons", "hello_odoo"),
        os.path.join(repo_path, "addons", "smart_procurement", "models"),
        os.path.join(repo_path, "addons", "smart_purchase_request", "migrations", "1.2.3"),
    ]
    for dir_path in dirs_to_remove:
        if os.path.exists(dir_path):
            try:
                import shutil
                shutil.rmtree(dir_path, ignore_errors=True)
                print(f"      ✓ Removed {os.path.basename(dir_path)}")
            except Exception as e:
                print(f"      ⚠️  Could not remove {dir_path}: {e}")

def git_status(repo_path):
    """Check git status"""
    print("[4/7] 📊 Checking git status...")
    code, out, err = run_command("git status --short", cwd=repo_path, timeout=10)
    if code == 0:
        if out.strip():
            print(f"      Changes detected:\n{out}")
        else:
            print("      ✓ Working directory clean")
    return code == 0

def git_add_commit(repo_path):
    """Add and commit changes"""
    print("[5/7] 💾 Adding and committing changes...")
    
    # Add all files
    code, out, err = run_command("git add .", cwd=repo_path, timeout=15)
    if code != 0:
        print(f"      ⚠️  Git add had issues: {err}")
    
    # Commit
    code, out, err = run_command(
        'git commit -m "feat: Add component import scripts and sample products"',
        cwd=repo_path,
        timeout=15
    )
    if code == 0:
        print("      ✓ Changes committed")
    elif "nothing to commit" in out or "nothing to commit" in err:
        print("      ℹ️  Nothing new to commit")
    else:
        print(f"      ⚠️  Commit had issues: {err}")

def git_push(repo_path):
    """Push to GitHub"""
    print("[6/7] 🚀 Pushing to GitHub...")
    code, out, err = run_command(
        "git push origin main --force",
        cwd=repo_path,
        timeout=60
    )
    if code == 0:
        print("      ✓ Successfully pushed to GitHub!")
        return True
    else:
        print(f"      ❌ Push failed: {err}")
        return False

def main():
    repo_path = os.path.dirname(os.path.abspath(__file__))
    
    print("=" * 50)
    print("   FORCE PUSH TO GITHUB")
    print("=" * 50)
    print()
    
    # Step by step process
    kill_git_processes()
    remove_lock_files(repo_path)
    clean_directories(repo_path)
    
    if not git_status(repo_path):
        print("\n❌ Git status check failed!")
        print("   There might be a stuck git process.")
        print("   Please manually restart your terminal and try again.")
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    git_add_commit(repo_path)
    success = git_push(repo_path)
    
    print()
    print("=" * 50)
    if success:
        print("   ✅ SUCCESS!")
        print("   Repository: https://github.com/oasis-mobile/odoo-manager")
    else:
        print("   ❌ PUSH FAILED")
        print("   Check:")
        print("   1. Internet connection")
        print("   2. GitHub authentication (git credential)")
        print("   3. Repository access permissions")
    print("=" * 50)
    print()
    
    print("[7/7] ✓ Done")
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
