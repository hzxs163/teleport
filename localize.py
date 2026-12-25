#!/usr/bin/env python3
"""
Teleport localization script.
Extracts user-facing strings from Java source, generates
values/strings.xml and values-zh/strings.xml, and patches
Java files to use string resources.

Strategy: find UI method calls by matching method name + opening
paren, then find the matching closing paren by counting depth.
Extract all string literals from within each call.
"""
import re, os, sys

JAVA_DIR = 'android/app/src/main/java'
RES_DIR = 'android/app/src/main/res'
VALUES_DIR = os.path.join(RES_DIR, 'values')
VALUES_ZH_DIR = os.path.join(RES_DIR, 'values-zh')

# Chinese translations for all user-facing strings
ZH = {
    # --- MainActivity: core UI ---
    "Teleport": "Teleport",
    "Map style. Tap to cycle Night, Day, Satellite.": "地图样式。点击切换夜间、日间、卫星图。",
    "Search a place or enter coordinates": "搜索地点或输入坐标",
    "Tap to drop a pin": "点击放置大头针",
    "Current location. Tap to centre on your real location. Long press to place the pin there.": "当前位置。点击定位到您的真实位置。长按可在此处放置大头针。",
    "Where to?": "去哪里？",
    "Search or tap the map to choose a spot": "搜索或点击地图选择位置",
    "Start": "开始",
    "Stop": "停止",
    "Map": "地图",
    "Routes": "路线",
    "Favourites": "收藏",
    "Settings": "设置",
    "Walk with the pad, or jump to exact coordinates.": "使用方向垫行走，或跳转到精确坐标。",
    "Latitude": "纬度",
    "Longitude": "经度",
    "Go to coordinates": "跳转到坐标",
    "Pin placed. Tap Start.": "已放置大头针。点击开始。",
    "Accuracy (metres)": "定位精度（米）",
    "Hold the pad to walk at 1.4 m/s.": "按住方向垫以 1.4 米/秒的速度行走。",
    "Move": "移动",
    "Save this pin, jump back to it any time.": "保存此大头针，随时跳转回来。",
    "Go to favourite": "跳转到收藏",
    "Save current pin as favourite": "将当前大头针保存为收藏",
    "Easy setup \u2014 no root needed.": "简易设置 \u2014 无需 root。",
    "1. Settings > About phone > tap Build number 7 times\n2. Settings > Developer Options > Mock location app > Teleport\n3. Come back here, tap the map, press Start": "1. 设置 > 关于手机 > 连点版本号 7 次\n2. 设置 > 开发者选项 > 模拟位置应用 > Teleport\n3. 回到这里，点击地图，按开始",
    "Open Developer Options": "打开开发者选项",
    "Open Settings > Developer Options manually": "手动打开设置 > 开发者选项",
    "Map style: tap the Night / Day / Satellite pill at the top. Some apps and games can detect mock locations.": "地图样式：点击顶部的夜间/日间/卫星图切换按钮。某些应用和游戏可能会检测到模拟位置。",
    "Map data: OpenFreeMap \u00b7 OpenMapTiles \u00a9 OpenStreetMap contributors. Satellite: Esri, Maxar, Earthstar Geographics.": "地图数据：OpenFreeMap \u00b7 OpenMapTiles \u00a9 OpenStreetMap 贡献者。卫星图：Esri, Maxar, Earthstar Geographics。",
    "Fake location is ON": "模拟定位已开启",
    "Pin placed": "已放置大头针",
    "Stop mock": "停止模拟",
    "Start mock": "开始模拟",
    "Place a pin first, then use the pad to walk.": "先放置大头针，然后使用方向垫行走。",
    "No favourite yet. Place a pin, then save it here.": "还没有收藏。先放置大头针，然后在这里保存。",
    "Saved favourite: ": "已保存收藏：",
    "Saved favourite is ready.": "收藏已保存。",
    "Place a pin first: tap the map or search a place.": "先放置大头针：点击地图或搜索地点。",
    "Favourite saved.": "收藏已保存。",
    "No favourite yet. Place a pin, then save it.": "还没有收藏。先放置大头针，然后保存。",
    "Favourite could not be read. Save it again.": "无法读取收藏。请重新保存。",
    "Tap the map, search a place, or enter coordinates first.": "先点击地图、搜索地点或输入坐标。",
    "Starting at ": "开始模拟：",
    "Mock stopped. Real GPS is back.": "模拟已停止，真实 GPS 已恢复。",
    "Map is still loading \u2014 tap the map in a moment.": "地图仍在加载 \u2014 请稍后点击地图。",
    "Tap anywhere on the map to drop your pin.": "点击地图任意位置放置大头针。",
    "Latitude must be -90 to 90, longitude -180 to 180.": "纬度必须在 -90 到 90 之间，经度必须在 -180 到 180 之间。",
    "Enter valid latitude and longitude numbers.": "请输入有效的经纬度数字。",
    "Searching for ": "搜索 ",
    "Place not found. Try another place name.": "未找到地点。请尝试其他地名。",
    "Search failed. Check internet and try again.": "搜索失败。检查网络并重试。",
    "Type a place name or coordinates first.": "先输入地名或坐标。",
    "Location permission denied, so the map can't show where you are. Allow it in Settings > Apps > Teleport > Permissions, or tap the target button.": "位置权限被拒绝，因此地图无法显示您的位置。请在设置 > 应用 > Teleport > 权限中允许，或点击定位按钮。",
    "Mock is running \u2014 showing your fake location. Stop it to see your real location.": "模拟定位运行中 \u2014 当前显示的是模拟定位。停止后即可查看真实位置。",
    "Allow location permission to show your current location.": "允许位置权限以显示您的当前位置。",
    "Location is not available on this device.": "此设备上无法获取位置。",
    "Location permission denied. Allow it in Settings > Apps > Teleport > Permissions.": "位置权限被拒绝。请在设置 > 应用 > Teleport > 权限中允许。",
    "Turn on device Location (GPS) in Settings, then tap the target button again.": "在设置中打开设备位置（GPS），然后再次点击定位按钮。",
    "Finding your location\u2026": "正在查找您的位置\u2026",
    "Couldn't get your location. Check GPS is on, try outdoors, then tap the target button again.": "无法获取您的位置。请检查 GPS 是否开启，到空旷处后再点击定位按钮。",
    " (": " (",
    " m)": " 米)",
    "Pin moved to your current location \u2014 mock updated": "大头针已移动到您的当前位置 \u2014 模拟已更新",
    "Pin placed at your current location. Tap Start": "大头针已放置在您的当前位置。点击开始",
    "Last known location": "上次已知位置",
    "You're here": "您在此处",
    "Long-press the target button to place the pin here.": "长按定位按钮在此处放置大头针。",
    " Note: mock is running, so this may show the mocked location, not real GPS.": " 注意：模拟定位运行中，此处可能显示的是模拟位置而非真实 GPS。",
    "Current location": "当前位置",
    "Night": "夜间",
    "Day": "日间",
    "Satellite": "卫星图",
    # --- MockService ---
    "Teleport mock location": "Teleport 模拟位置",
    "Shows while Teleport is mocking your location": "Teleport 进行位置模拟时显示",
    "Teleport is mocking location": "Teleport 正在模拟位置",
    "Not allowed yet. Go to Settings > Developer Options > Mock location app and select Teleport, then tap Start again.": "尚未授权。请前往设置 > 开发者选项 > 模拟位置应用并选择 Teleport，然后再次点击开始。",
    "Could not start mock location: ": "无法启动模拟位置：",
    "Mock permission lost. Select Teleport in Developer Options > Mock location app.": "模拟位置权限已失效。请在开发者选项 > 模拟位置应用中选择 Teleport。",
    # --- Concatenated parts ---
    "Location permission denied, so the map can't show ": "位置权限被拒绝，因此地图无法显示您的",
    "where you are. Allow it in Settings > Apps > ": "位置。请在设置 > 应用 > ",
    "Teleport > Permissions, or tap the target button.": "Teleport > 权限中允许，或点击定位按钮。",
    "Location permission denied. Allow it in Settings > Apps > ": "位置权限被拒绝。请在设置 > 应用 > ",
    "Map style: tap the Night / Day / Satellite pill at the top. ": "地图样式：点击顶部的夜间/日间/卫星图切换按钮。 ",
    "Some apps and games can detect mock locations.": "某些应用和游戏可能会检测到模拟位置。",
    "Map data: OpenFreeMap \u00b7 OpenMapTiles \u00b7 ": "地图数据：OpenFreeMap \u00b7 OpenMapTiles \u00b7 ",
    "\u00a9 OpenStreetMap contributors. ": "\u00a9 OpenStreetMap 贡献者。 ",
    "Satellite: Esri, Maxar, Earthstar Geographics.": "卫星图：Esri, Maxar, Earthstar Geographics。",
    "Mock is running \u2014 showing your fake location. ": "模拟定位运行中 \u2014 当前显示的是模拟定位。 ",
    "Stop it to see your real location.": "停止后即可查看真实位置。",
    "Long-press the target button to place the pin here.": "长按定位按钮在此处放置大头针。",
    " Note: mock is running, so this may show the mocked location, not real GPS.": " 注意：模拟定位运行中，此处可能显示的是模拟位置而非真实 GPS。",
    "Current location. Tap to centre on your real location. ": "当前位置。点击定位到您的真实位置。 ",
    "Long press to place the pin there.": "长按可在此处放置大头针。",
    "Couldn't get your location. Check GPS is on, ": "无法获取您的位置。请检查 GPS 是否开启， ",
    "try outdoors, then tap the target button again.": "请到空旷处，然后再次点击定位按钮。",
    " \u00b7 ": " \u00b7 ",
    "longitude -180 to 180.": "经度必须在 -180 到 180 之间。",
    "Latitude must be -90 to 90, ": "纬度必须在 -90 到 90 之间，",
    # --- Missing concatenated parts ---
    ", ": ", ",
    ". Long-press the target button to place the pin here.": ". 长按定位按钮在此处放置大头针。",
    " Note: mock is running, so this may show ": " 注意：模拟定位运行中，此处可能显示 ",
    "the mocked location, not real GPS.": "模拟位置而非真实 GPS。",
    "the target button again.": "定位按钮。",
    "Not allowed yet. Go to Settings > Developer Options > ": "尚未授权。请前往设置 > 开发者选项 > ",
    "Mock location app and select Teleport, then tap Start again.": "模拟位置应用并选择 Teleport，然后再次点击开始。",
    "Teleport > Permissions.": "Teleport > 权限。",
    "1. Settings > About phone > tap Build number 7 times\\n": "1. 设置 > 关于手机 > 连点版本号 7 次\\n",
    "2. Settings > Developer Options > Mock location app > Teleport\\n": "2. 设置 > 开发者选项 > 模拟位置应用 > Teleport\\n",
    "3. Come back here, tap the map, press Start": "3. 回到这里，点击地图，按开始",
    # --- Missing split parts ---
    "Turn on device Location (GPS) in Settings, then tap ": "在设置中打开设备位置（GPS），然后再次点击 ",
    "Mock location app and select Teleport, then tap Start again.": "模拟位置应用并选择 Teleport，然后再次点击开始。",
}

# Strings that should NOT be localized
SKIP = {
    'teleport', 'lat', 'lng', 'accuracy', 'fav_lat', 'fav_lng',
    'map_layer_v3', 'guide_seen_v3',
    'app.mocklocation.START', 'app.mocklocation.STOP', 'app.mocklocation.UPDATE',
    'satellites', 'teleport_mock', 'Android', 'UTF-8',
    'TeleportMockLocation/3.0 (Android)',
    'file:///android_asset/map.html?lat=',
    'if(window.setSheetTop){setSheetTop(',
    'if(window.setLayer){setLayer(\'',
    'if(window.setPin){setPin(',
    'if(window.setAccuracy){setAccuracy(',
    'if(window.showCurrentLocation){showCurrentLocation(',
    'if(window.getCenter){getCenter()',
    'window.getCenter ? getCenter() : \'\'',
    'application/json', 'text/html,application/xhtml',
    'mock_location', 'mock',
    # Format strings
    '%.6f, %.6f', '%.4f', '%.6f',
    # Map layer identifiers (lowercase, used in comparisons)
    'night', 'day', 'satellite',
    # Numbers used as hints/values
    '5',
    # Short operator fragments
    ' + ', ' +', '+ ',
}

# UI method names
UI_METHODS = [
    'label', 'panelButton', 'panelInput', 'panelShell',
    'toast', 'setStatus', 'setText', 'setHint', 'setContentDescription',
    'setDescription', 'setContentTitle',
]

def convert_unicode(s):
    """Convert Java \\uXXXX escape sequences to actual characters."""
    return re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), s)

def should_skip(s):
    if s in SKIP: return True
    if len(s) <= 1: return True
    if '://' in s: return True
    if s.startswith('if(') or s.startswith('window.'): return True
    if s.startswith('file:'): return True
    if re.match(r'^[a-z_]+\.[a-z_]+\(', s): return True
    if '%' in s and ('%f' in s or '%d' in s or '%s' in s): return True
    return False

def sanitize(s):
    n = re.sub(r'[^a-zA-Z0-9]', '_', s)
    n = re.sub(r'_+', '_', n).strip('_').lower()
    if not n: n = 'str'
    if len(n) > 60: n = n[:60]
    if not n[0].isalpha(): n = 's_' + n  # resource names must start with a letter
    return n

def find_method_calls(code, method_names):
    """Find all UI method calls by matching name + ( and finding matching ).
    Skips parentheses inside string literals."""
    calls = []
    for name in method_names:
        pattern = r'\b' + re.escape(name) + r'\s*\('
        for m in re.finditer(pattern, code):
            start = m.start()
            paren_pos = m.end() - 1  # position of '('
            depth = 1
            i = paren_pos + 1
            in_string = False
            while i < len(code) and depth > 0:
                ch = code[i]
                # Track string literal state
                if ch == '"' and (i == 0 or code[i-1] != '\\'):
                    in_string = not in_string
                if not in_string:
                    if ch == '(':
                        depth += 1
                    elif ch == ')':
                        depth -= 1
                i += 1
            if depth == 0:
                calls.append(code[start:i])
    return calls

def extract(java_files):
    """Extract all user-facing string literals from Java files."""
    strings = {}
    for jf in java_files:
        with open(jf, encoding='utf-8') as f:
            c = f.read()

        # Find all UI method calls
        calls = find_method_calls(c, UI_METHODS)

        # Also handle lastError assignments (including concatenations)
        for m in re.finditer(r'lastError\s*=\s*([^;]+);', c):
            expr = m.group(1)
            for sm in re.finditer(r'"([^"]*)"', expr):
                s = convert_unicode(sm.group(1))
                if s and not should_skip(s) and s not in strings:
                    strings[s] = sanitize(s)

        # Also handle navNames array
        for m in re.finditer(r'String\[\]\s+navNames\s*=\s*\{([^}]*)\}', c):
            items_str = m.group(1)
            for item in items_str.split(','):
                s = convert_unicode(item.strip().strip('"'))
                if s and not should_skip(s) and s not in strings:
                    strings[s] = sanitize(s)

        # Extract string literals from each method call
        for call in calls:
            for sm in re.finditer(r'"([^"]*)"', call):
                s = convert_unicode(sm.group(1))
                if s and not should_skip(s) and s not in strings:
                    strings[s] = sanitize(s)

    return strings

def xml_esc(s):
    # Android string resources require \' for apostrophes and \" for quotes;
    # &apos;/&quot; are XML-decoded before aapt2 checks Android escaping.
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return s.replace('"', '\\"').replace("'", "\\'")

def dedup_names(strings):
    """Make every resource name unique in-place, so the names used by
    strings.xml and the R.string references in patched Java stay in sync."""
    used = set()
    for orig in list(strings):
        base = strings[orig]
        name = base
        n = 1
        while name in used:
            n += 1
            name = f"{base}_{n}"
        used.add(name)
        strings[orig] = name
    return strings

def gen_xml(strings, trans, out):
    """Generate strings.xml from a dict of original->name."""
    lines = ['<?xml version="1.0" encoding="utf-8"?>', '<resources>']
    for orig, name in sorted(strings.items(), key=lambda kv: kv[1]):
        text = trans.get(orig, orig)
        lines.append(f'    <string name="{name}">{xml_esc(text)}</string>')
    lines.append('</resources>')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

def patch_java(jf, strings):
    """Patch Java file to replace string literals with R.string references."""
    with open(jf, encoding='utf-8') as f:
        c = f.read()

    reps = {orig: f'getString(R.string.{name})' for orig, name in strings.items()}

    def lookup(s):
        # reps keys are unicode-normalised (\u00b7 -> ·), source literals may not be
        if s in reps:
            return reps[s]
        converted = convert_unicode(s)
        if converted in reps:
            return reps[converted]
        return None

    # Find all method calls with their positions (string-aware paren matching)
    call_positions = []
    for name in UI_METHODS:
        pattern = r'\b' + re.escape(name) + r'\s*\('
        for m in re.finditer(pattern, c):
            start = m.start()
            paren_pos = m.end() - 1
            depth = 1
            i = paren_pos + 1
            in_string = False
            while i < len(c) and depth > 0:
                ch = c[i]
                if ch == '"' and (i == 0 or c[i-1] != '\\'):
                    in_string = not in_string
                if not in_string:
                    if ch == '(':
                        depth += 1
                    elif ch == ')':
                        depth -= 1
                i += 1
            if depth == 0:
                call_positions.append((start, i))

    # Sort by start position (descending) so we can replace from end to start
    call_positions.sort(reverse=True)

    for start, end in call_positions:
        call_text = c[start:end]
        # Find all string literals in this call and replace them
        literals = list(re.finditer(r'"([^"]*)"', call_text))
        for lm in reversed(literals):
            r = lookup(lm.group(1))
            if r:
                call_text = call_text[:lm.start()] + r + call_text[lm.end():]
        c = c[:start] + call_text + c[end:]

    # Handle lastError assignments (including concatenations).
    # Collect matches first, then replace back-to-front: earlier
    # replacements change string length, which would shift the
    # positions of later matches if we iterated forward.
    last_matches = list(re.finditer(r'(lastError\s*=\s*)([^;]+);', c))
    for m in reversed(last_matches):
        expr = m.group(2)
        literals = list(re.finditer(r'"([^"]*)"', expr))
        for lm in reversed(literals):
            r = lookup(lm.group(1))
            if r:
                expr = expr[:lm.start()] + r + expr[lm.end():]
        c = c[:m.start()] + m.group(1) + expr + ';' + c[m.end():]

    # Handle navNames array
    nav_pat = r'(String\[\]\s+navNames\s*=\s*\{)([^}]*)(\})'
    def nav_repl(m, reps=reps, lookup=lookup):
        prefix, items_str, suffix = m.group(1), m.group(2), m.group(3)
        items = []
        for item in items_str.split(','):
            item = item.strip()
            if item.startswith('"') and item.endswith('"'):
                r = lookup(item[1:-1])
                if r:
                    items.append(r)
                else:
                    items.append(item)
            else:
                items.append(item)
        return prefix + ', '.join(items) + suffix
    c = re.sub(nav_pat, nav_repl, c)

    with open(jf, 'w', encoding='utf-8') as f:
        f.write(c)

def main():
    jfs = []
    for root, _, files in os.walk(JAVA_DIR):
        for fn in files:
            if fn.endswith('.java'):
                jfs.append(os.path.join(root, fn))
    if not jfs:
        print("No Java files found", file=sys.stderr)
        sys.exit(1)

    strings = dedup_names(extract(jfs))
    print(f"Extracted {len(strings)} strings")

    gen_xml(strings, {}, os.path.join(VALUES_DIR, 'strings.xml'))
    gen_xml(strings, ZH, os.path.join(VALUES_ZH_DIR, 'strings.xml'))

    for jf in jfs:
        patch_java(jf, strings)
    print("Done")

if __name__ == '__main__':
    main()