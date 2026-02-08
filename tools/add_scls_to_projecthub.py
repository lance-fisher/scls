"""
SCLS ProjectHub Registration Script

Run this on your Windows PC where ProjectHub lives.
It will auto-detect the data format and add SCLS as a project.

Usage:
    python add_scls_to_projecthub.py

Requires: Python 3.6+ (standard library only)
"""

import json
import os
import sys
import glob

# ProjectHub location
PROJECT_HUB_DIR = r"D:\ProjectsHome\project-hub"

# SCLS project card
SCLS_PROJECT = {
    "name": "SCLS (Scratchpad Continual Learning)",
    "description": "Persistent, file-based continual learning system. Logs mistakes, preferences, decisions, and session history in versioned markdown. Makes AI workflows improve over time.",
    "status": "active",
    "platform": ["PC"],
    "tags": ["PC"],
    "path": r"D:\ProjectsHome\exo",
    "repo": "lance-fisher/exo",
    "branch": "claude/init-scls-uOi0s",
    "category": "active",
}


def find_projects_json():
    """Look for projects.json or similar data files."""
    candidates = [
        os.path.join(PROJECT_HUB_DIR, "projects.json"),
        os.path.join(PROJECT_HUB_DIR, "data", "projects.json"),
        os.path.join(PROJECT_HUB_DIR, "db.json"),
        os.path.join(PROJECT_HUB_DIR, "data.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path

    # Search for any JSON file that contains project data
    for json_file in glob.glob(os.path.join(PROJECT_HUB_DIR, "**", "*.json"), recursive=True):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Check if it looks like project data
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                if any(k in data[0] for k in ["name", "path", "status", "description"]):
                    return json_file
            if isinstance(data, dict):
                for key, val in data.items():
                    if isinstance(val, list) and len(val) > 0 and isinstance(val[0], dict):
                        if any(k in val[0] for k in ["name", "path", "status", "description"]):
                            return json_file
        except (json.JSONDecodeError, UnicodeDecodeError, PermissionError):
            continue
    return None


def find_server_py():
    """Look for server.py with embedded project data."""
    candidates = [
        os.path.join(PROJECT_HUB_DIR, "server.py"),
        os.path.join(PROJECT_HUB_DIR, "app.py"),
        os.path.join(PROJECT_HUB_DIR, "main.py"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def add_to_json_file(filepath):
    """Add SCLS project to a JSON data file."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Check if SCLS already exists
    def already_exists(projects):
        for p in projects:
            if isinstance(p, dict) and "SCLS" in p.get("name", ""):
                print("SCLS project already exists in ProjectHub. Skipping.")
                return True
        return False

    if isinstance(data, list):
        if already_exists(data):
            return False
        data.append(SCLS_PROJECT)
    elif isinstance(data, dict):
        # Find the list of projects within the dict
        for key, val in data.items():
            if isinstance(val, list) and len(val) > 0 and isinstance(val[0], dict):
                if already_exists(val):
                    return False
                val.append(SCLS_PROJECT)
                break
        else:
            # Try common key names
            for key in ["projects", "items", "data", "entries"]:
                if key in data and isinstance(data[key], list):
                    if already_exists(data[key]):
                        return False
                    data[key].append(SCLS_PROJECT)
                    break
            else:
                print(f"Could not find project list in {filepath}")
                print(f"File structure: {list(data.keys()) if isinstance(data, dict) else type(data)}")
                return False

    # Write back
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Added SCLS project to: {filepath}")
    return True


def show_server_info(filepath):
    """Read server.py and show relevant project data sections."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    print(f"\nFound server file: {filepath}")
    print(f"File size: {len(content)} characters")
    print()

    # Look for project data patterns
    import re
    patterns = [
        r"projects\s*=\s*\[",
        r"PROJECTS\s*=\s*\[",
        r"projects_data",
        r"project_list",
        r"load_projects",
        r"scan_projects",
        r"projects\.json",
    ]

    found_patterns = []
    for pattern in patterns:
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        if matches:
            found_patterns.append((pattern, matches))

    if found_patterns:
        print("Found project-related code sections:")
        for pattern, matches in found_patterns:
            for m in matches:
                start = max(0, m.start() - 100)
                end = min(len(content), m.end() + 300)
                snippet = content[start:end]
                print(f"\n--- Pattern: {pattern} (char {m.start()}) ---")
                print(snippet)
                print("---")
    else:
        print("No obvious project data patterns found in server.py.")
        print("Showing first 200 lines:")
        for i, line in enumerate(content.split("\n")[:200], 1):
            print(f"  {i}: {line}")

    return content


def try_api():
    """Try to add project via HTTP API if server is running."""
    try:
        import urllib.request
        import urllib.error

        # Try GET first to see what endpoints exist
        endpoints = [
            "http://localhost:8090/api/projects",
            "http://localhost:8090/api/project",
            "http://localhost:8090/projects",
        ]

        for url in endpoints:
            try:
                req = urllib.request.Request(url)
                resp = urllib.request.urlopen(req, timeout=3)
                data = json.loads(resp.read().decode())
                print(f"\nAPI endpoint found: {url}")
                print(f"Response type: {type(data)}")
                if isinstance(data, list):
                    print(f"Contains {len(data)} projects")
                elif isinstance(data, dict):
                    print(f"Keys: {list(data.keys())}")

                # Try POST to add project
                post_data = json.dumps(SCLS_PROJECT).encode("utf-8")
                post_req = urllib.request.Request(
                    url,
                    data=post_data,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    post_resp = urllib.request.urlopen(post_req, timeout=5)
                    print(f"POST succeeded: {post_resp.status}")
                    print(f"Response: {post_resp.read().decode()[:500]}")
                    return True
                except urllib.error.HTTPError as e:
                    print(f"POST to {url} returned {e.code}: {e.read().decode()[:200]}")
                except Exception as e:
                    print(f"POST to {url} failed: {e}")

            except urllib.error.HTTPError as e:
                print(f"GET {url} returned {e.code}")
            except urllib.error.URLError:
                continue
            except Exception:
                continue

        print("No API endpoints responded.")
    except Exception as e:
        print(f"API check failed: {e}")
    return False


def main():
    print("=" * 60)
    print("SCLS ProjectHub Registration")
    print("=" * 60)

    if not os.path.exists(PROJECT_HUB_DIR):
        print(f"\nProjectHub directory not found: {PROJECT_HUB_DIR}")
        print("Checking alternative locations...")
        alt_dirs = [
            os.path.expanduser(r"~\ProjectsHome\project-hub"),
            r"C:\ProjectsHome\project-hub",
            r"E:\ProjectsHome\project-hub",
        ]
        for alt in alt_dirs:
            if os.path.exists(alt):
                print(f"Found at: {alt}")
                global PROJECT_HUB_DIR
                PROJECT_HUB_DIR = alt
                break
        else:
            print("ProjectHub not found in any standard location.")
            print("Please edit PROJECT_HUB_DIR in this script.")
            sys.exit(1)

    print(f"\nProjectHub directory: {PROJECT_HUB_DIR}")
    print(f"Contents: {os.listdir(PROJECT_HUB_DIR)}")

    # Strategy 1: Try the API if server is running
    print("\n--- Trying API ---")
    if try_api():
        print("\nDone. SCLS added via API.")
        return

    # Strategy 2: Find and modify projects.json
    print("\n--- Looking for projects.json ---")
    json_path = find_projects_json()
    if json_path:
        print(f"Found: {json_path}")
        if add_to_json_file(json_path):
            print("\nDone. SCLS added to projects data file.")
            print("Restart ProjectHub or hit Scan to see the new entry.")
            return

    # Strategy 3: Inspect server.py for embedded data
    print("\n--- Inspecting server file ---")
    server_path = find_server_py()
    if server_path:
        content = show_server_info(server_path)
        print("\n" + "=" * 60)
        print("Could not auto-add. Server.py analysis printed above.")
        print("Manual step: find the project list in server.py and add:")
        print(json.dumps(SCLS_PROJECT, indent=2))
        return

    print("\nCould not find project data store.")
    print(f"Directory listing of {PROJECT_HUB_DIR}:")
    for f in os.listdir(PROJECT_HUB_DIR):
        full = os.path.join(PROJECT_HUB_DIR, f)
        size = os.path.getsize(full) if os.path.isfile(full) else "dir"
        print(f"  {f:40s} {size}")


if __name__ == "__main__":
    main()
