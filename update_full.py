#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VnzMousePro - update_full.py (PART 1/2)
Engine MSI App Player no Android. Rode em ~/msi-pro/VnzMousePro.
Depois: python update_full.py && git add . && git commit -m "MSI App Player engine" && git push
"""
import os, re, sys, pathlib

ROOT = pathlib.Path.cwd()

def find_package() -> str:
    bg = ROOT / "app" / "build.gradle.kts"
    if not bg.exists():
        print("ERRO: rode da raiz do projeto (onde está app/build.gradle.kts)."); sys.exit(1)
    t = bg.read_text(encoding="utf-8")
    m = re.search(r'namespace\s*=\s*"([^"]+)"', t) or re.search(r'applicationId\s*=\s*"([^"]+)"', t)
    if not m: print("ERRO: namespace não encontrado."); sys.exit(1)
    return m.group(1)

PACKAGE   = find_package()
PKG_PATH  = PACKAGE.replace(".", "/")
JAVA_DIR  = ROOT / "app" / "src" / "main" / "java" / PKG_PATH
RES       = ROOT / "app" / "src" / "main" / "res"
DRAWABLE  = RES / "drawable"
LAYOUT    = RES / "layout"
VALUES    = RES / "values"
MANIFEST  = ROOT / "app" / "src" / "main" / "AndroidManifest.xml"
for d in (JAVA_DIR, DRAWABLE, LAYOUT, VALUES):
    d.mkdir(parents=True, exist_ok=True)
print(f"[i] package={PACKAGE}")
print(f"[i] java.dir={JAVA_DIR}")

def write(path: pathlib.Path, content: str):
    path.write_text(content, encoding="utf-8")
    print(f"  [ok] {path.relative_to(ROOT)}")

def tpl(content: str) -> str:
    """Substitui __PACKAGE__ pelo pacote real."""
    return content.replace("__PACKAGE__", PACKAGE)

# ============================================================
# 1) GRADLE
# ============================================================
def add_deps(txt, deps):
    if "dependencies {" not in txt:
        return txt + "\n\ndependencies {\n" + "\n".join(f'    implementation("{d}")' for d in deps) + "\n}\n"
    start = txt.index("dependencies {") + len("dependencies {")
    depth, i = 1, start
    while i < len(txt) and depth > 0:
        if txt[i] == '{': depth += 1
        elif txt[i] == '}': depth -= 1
        i += 1
    close = i - 1
    existing = txt[start:close]
    lines = [f'    implementation("{d}")' for d in deps if d not in existing]
    if lines:
        txt = txt[:close] + "\n    // VnzMousePro engine deps\n" + "\n".join(lines) + "\n" + txt[close:]
    return txt

gd = ROOT / "app" / "build.gradle.kts"
g = gd.read_text(encoding="utf-8")
g = add_deps(g, [
    "dev.rikka.shizuku:api:13.1.5",
    "dev.rikka.shizuku:provider:13.1.5",
    "com.google.code.gson:gson:2.10.1",
    "androidx.recyclerview:recyclerview:1.3.2",
    "androidx.constraintlayout:constraintlayout:2.1.4",
    "androidx.core:core-ktx:1.12.0",
    "androidx.appcompat:appcompat:1.6.1",
])
gd.write_text(g, encoding="utf-8")
print(f"  [ok] app/build.gradle.kts (deps)")

# ============================================================
# 2) MANIFEST (Splash como launcher + permissões + ShizukuProvider)
# ============================================================
def update_manifest():
    if not MANIFEST.exists():
        print("  [!] AndroidManifest.xml não encontrado."); return
    txt = MANIFEST.read_text(encoding="utf-8")

    # permissões obrigatórias
    for p in ("android.permission.SYSTEM_ALERT_WINDOW",
              "android.permission.FOREGROUND_SERVICE",
              "android.permission.FOREGROUND_SERVICE_SPECIAL_USE",
              "android.permission.POST_NOTIFICATIONS",
              "android.permission.VIBRATE",
              "android.permission.ACCESS_NETWORK_STATE"):
        if p not in txt:
            txt = re.sub(r'(<application)', f'<uses-permission android:name="{p}"/>\n    \\1', txt, count=1)

    # Shizuku provider
    if "ShizukuProvider" not in txt:
        prov = (
            '        <provider\n'
            '            android:name="rikka.shizuku.ShizukuProvider"\n'
            '            android:authorities="${applicationId}.shizuku"\n'
            '            android:multiprocess="false"\n'
            '            android:enabled="true"\n'
            '            android:exported="true" />\n'
        )
        txt = txt.replace("</application>", prov + "    </application>", 1)

    # Splash launcher
    if "SplashActivity" not in txt:
        splash = (
            '        <activity\n'
            '            android:name=".SplashActivity"\n'
            '            android:screenOrientation="landscape"\n'
            '            android:exported="true"\n'
            '            android:theme="@style/Theme.VnzSplash">\n'
            '            <intent-filter>\n'
            '                <action android:name="android.intent.action.MAIN" />\n'
            '                <category android:name="android.intent.category.LAUNCHER" />\n'
            '            </intent-filter>\n'
            '        </activity>\n'
        )
        txt = txt.replace("</application>", splash + "    </application>", 1)

    # MainActivity landscape + theme
    def repl(m):
        tag, end = m.group(1), m.group(2)
        if "android:screenOrientation" not in tag:
            tag += ' android:screenOrientation="landscape"'
        if "android:theme" not in tag:
            tag += ' android:theme="@style/Theme.VnzMousePro"'
        return tag + end
    txt = re.sub(r'(<activity[^>]*android:name="[^"]*\.MainActivity"[^>]*?)(\s*/?>)', repl, txt)

    MANIFEST.write_text(txt, encoding="utf-8")
    print("  [ok] AndroidManifest.xml")

update_manifest()

# ============================================================
# 3) VALUES
# ============================================================
write(VALUES / "colors_vnz.xml", '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- MSI App Player palette -->
    <color name="msi_bg">#09090C</color>
    <color name="msi_bg_soft">#0F0F14</color>
    <color name="msi_card">#141419</color>
    <color name="msi_card_2">#1A1A22</color>
    <color name="msi_border">#252530</color>
    <color name="msi_border_soft">#1E1E28</color>
    <color name="msi_red">#E60012</color>
    <color name="msi_red_neon">#FF1E32</color>
    <color name="msi_red_dim">#8A0010</color>
    <color name="msi_green">#00E676</color>
    <color name="msi_gray">#6B6B78</color>
    <color name="msi_text">#FFFFFF</color>
    <color name="msi_text_dim">#A0A0B0</color>
    <color name="msi_transparent">#00000000</color>
    <color name="msi_grad_end">#D909090C</color>
    <color name="msi_dock_bg">#E6111115</color>
    <color name="msi_dock_icon">#F0F0F5</color>
    <color name="msi_grid_dot">#28282F</color>
    <color name="msi_toast_bg">#CC0F0F14</color>
    <color name="msi_white_10">#1AFFFFFF</color>
    <color name="msi_white_20">#33FFFFFF</color>
    <color name="msi_white_40">#66FFFFFF</color>
    <color name="msi_white_60">#99FFFFFF</color>
</resources>
''')

write(VALUES / "strings_vnz.xml", '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">Vnz Mouse Pro</string>
    <string name="vnz_app_title">Vnz Mouse Pro</string>
    <string name="vnz_by">By Vnz</string>
    <string name="vnz_add_game">+ Add Game</string>
    <string name="vnz_start_game">Start Game</string>
    <string name="vnz_tab_start">Start Game</string>
    <string name="vnz_tab_controls">Controls &amp; Macros</string>
    <string name="vnz_tab_engine">Engine Settings</string>
    <string name="vnz_not_connected">Not connected</string>
    <string name="vnz_mouse_connected">Mouse Connected</string>
    <string name="vnz_keyboard_connected">Keyboard Connected</string>
    <string name="vnz_activate">Activate</string>
    <string name="vnz_active">Active</string>
    <string name="vnz_empty_library">Nenhum jogo na estante.\\nToque em + Add Game.</string>
    <string name="vnz_dialog_title">Adicionar Jogo</string>
    <string name="vnz_search_hint">Pesquisar jogo instalado...</string>
    <string name="vnz_add">ADD</string>
    <string name="vnz_remove">REMOVE</string>
    <string name="vnz_splash_status1">Iniciando Engine MSI...</string>
    <string name="vnz_splash_status2">Conectando Shizuku Bridge...</string>
    <string name="vnz_splash_status3">Carregando Mapeamento...</string>
    <string name="vnz_splash_status4">Pronto.</string>
</resources>
''')

write(VALUES / "themes_vnz.xml", '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.VnzMousePro" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">@color/msi_bg</item>
        <item name="android:statusBarColor">@color/msi_bg</item>
        <item name="android:navigationBarColor">@color/msi_bg</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="colorPrimary">@color/msi_red</item>
        <item name="colorAccent">@color/msi_red_neon</item>
    </style>
    <style name="Theme.VnzSplash" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">@color/msi_bg</item>
        <item name="android:statusBarColor">@color/msi_bg</item>
        <item name="android:navigationBarColor">@color/msi_bg</item>
        <item name="android:windowLightStatusBar">false</item>
    </style>
    <style name="Theme.VnzOverlay" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">@android:color/transparent</item>
        <item name="android:windowIsTranslucent">true</item>
        <item name="android:windowNoTitle">true</item>
        <item name="android:windowContentOverlay">@null</item>
        <item name="android:backgroundDimEnabled">false</item>
    </style>
</resources>
''')

# ============================================================
# 4) VETORES (ícones MSI + controles)
# ============================================================
VECTORS = {
"ic_mouse.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M13,1.07V9h7C20,4.92 16.95,1.56 13,1.07zM4,15c0,4.42 3.58,8 8,8s8,-3.58 8,-8v-4H4V15zM11,1.07C7.05,1.56 4,4.92 4,9h7V1.07z"/></vector>''',
"ic_keyboard.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M20,5H4c-1.1,0 -1.99,0.9 -1.99,2L2,17c0,1.1 0.9,2 2,2h16c1.1,0 2,-0.9 2,-2V7C22,5.9 21.1,5 20,5zM11,8h2v2h-2V8zM11,11h2v2h-2V11zM8,8h2v2H8V8zM8,11h2v2H8V11zM7,13H5v-2h2V13zM7,10H5V8h2V10zM16,17H8v-2h8V17zM16,13h-2v-2h2V13zM16,10h-2V8h2V10zM19,13h-2v-2h2V13zM19,10h-2V8h2V10z"/></vector>''',
"ic_gamepad.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M21.58,16.09l-1.09,-7.66C20.21,6.46 18.52,5 16.53,5H7.47C5.48,5 3.79,6.46 3.51,8.43l-1.09,7.66C2.2,17.63 3.39,19 4.94,19h0.68c0.7,0 1.36,-0.32 1.8,-0.87L8.8,16.6c0.38,-0.48 0.96,-0.76 1.57,-0.76h3.26c0.61,0 1.19,0.28 1.57,0.76l1.38,1.53c0.44,0.55 1.1,0.87 1.8,0.87h0.68C20.61,19 21.8,17.63 21.58,16.09zM8.5,13.5c-0.28,0 -0.5,-0.22 -0.5,-0.5v-0.5H7.5c-0.28,0 -0.5,-0.22 -0.5,-0.5s0.22,-0.5 0.5,-0.5H8V11c0,-0.28 0.22,-0.5 0.5,-0.5S9,10.72 9,11v0.5h0.5c0.28,0 0.5,0.22 0.5,0.5s-0.22,0.5 -0.5,0.5H9V13C9,13.28 8.78,13.5 8.5,13.5zM15.5,14c-0.83,0 -1.5,-0.67 -1.5,-1.5s0.67,-1.5 1.5,-1.5s1.5,0.67 1.5,1.5S16.33,14 15.5,14zM18,11c-0.83,0 -1.5,-0.67 -1.5,-1.5S17.17,8 18,8s1.5,0.67 1.5,1.5S18.83,11 18,11z"/></vector>''',
"ic_crosshair.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,8c-2.21,0 -4,1.79 -4,4s1.79,4 4,4s4,-1.79 4,-4S14.21,8 12,8zM12,14c-1.1,0 -2,-0.9 -2,-2s0.9,-2 2,-2s2,0.9 2,2S13.1,14 12,14zM20.94,11c-0.46,-4.17 -3.77,-7.48 -7.94,-7.94V1h-2v2.06C6.83,3.52 3.52,6.83 3.06,11H1v2h2.06c0.46,4.17 3.77,7.48 7.94,7.94V23h2v-2.06c4.17,-0.46 7.48,-3.77 7.94,-7.94H23v-2H20.94zM12,19c-3.87,0 -7,-3.13 -7,-7s3.13,-7 7,-7s7,3.13 7,7S15.87,19 12,19z"/></vector>''',
"ic_logo_msi.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="40dp" android:height="40dp" android:viewportWidth="40" android:viewportHeight="40"><path android:fillColor="#E60012" android:pathData="M6,4 L34,4 L38,10 L38,26 L20,38 L2,26 L2,10 Z"/><path android:fillColor="#FF1E32" android:pathData="M10,10 L20,18 L30,10 L30,22 L20,30 L10,22 Z"/><path android:fillColor="#0B0B0E" android:pathData="M17,13 L20,17 L23,13 L23,20 L20,24 L17,20 Z"/></vector>''',
"ic_plus.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M19,13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/></vector>''',
"ic_close.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M19,6.41L17.59,5 12,10.59 6.41,5 5,6.41 10.59,12 5,17.59 6.41,19 12,13.41 17.59,19 19,17.59 13.41,12z"/></vector>''',
"ic_lock.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M18,8h-1V6c0,-2.76 -2.24,-5 -5,-5S7,3.24 7,6v2H6c-1.1,0 -2,0.9 -2,2v10c0,1.1 0.9,2 2,2h12c1.1,0 2,-0.9 2,-2V10c0,-1.1 -0.9,-2 -2,-2zM12,17c-1.1,0 -2,-0.9 -2,-2s0.9,-2 2,-2s2,0.9 2,2S13.1,17 12,17zM15.1,8H8.9V6c0,-1.71 1.39,-3.1 3.1,-3.1s3.1,1.39 3.1,3.1V8z"/></vector>''',
"ic_unlock.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,17c1.1,0 2,-0.9 2,-2s-0.9,-2 -2,-2s-2,0.9 -2,2S10.9,17 12,17zM18,8h-1V6c0,-2.76 -2.24,-5 -5,-5S7,3.24 7,6h1.9c0,-1.71 1.39,-3.1 3.1,-3.1s3.1,1.39 3.1,3.1v2H6c-1.1,0 -2,0.9 -2,2v10c0,1.1 0.9,2 2,2h12c1.1,0 2,-0.9 2,-2V10c0,-1.1 -0.9,-2 -2,-2zM18,20H6V10h12V20z"/></vector>''',
"ic_eye.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,4.5C7,4.5 2.73,7.61 1,12c1.73,4.39 6,7.5 11,7.5s9.27,-3.11 11,-7.5c-1.73,-4.39 -6,-7.5 -11,-7.5zM12,17c-2.76,0 -5,-2.24 -5,-5s2.24,-5 5,-5s5,2.24 5,5s-2.24,5 -5,5zM12,9c-1.66,0 -3,1.34 -3,3s1.34,3 3,3s3,-1.34 3,-3s-1.34,-3 -3,-3z"/></vector>''',
"ic_record.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#E60012" android:pathData="M12,2C6.48,2 2,6.48 2,12s4.48,10 10,10s10,-4.48 10,-10S17.52,2 12,2z"/></vector>''',
"ic_chevron_right.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M10,6L8.59,7.41 13.17,12l-4.58,4.59L10,18l6,-6z"/></vector>''',
"ic_gear.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M19.14,12.94c0.04,-0.3 0.06,-0.61 0.06,-0.94c0,-0.32 -0.02,-0.64 -0.07,-0.94l2.03,-1.58c0.18,-0.14 0.23,-0.41 0.12,-0.61l-1.92,-3.32c-0.12,-0.22 -0.37,-0.29 -0.59,-0.22l-2.39,0.96c-0.5,-0.38 -1.03,-0.7 -1.62,-0.94L14.4,2.81c-0.04,-0.24 -0.24,-0.41 -0.48,-0.41h-3.84c-0.24,0 -0.43,0.17 -0.47,0.41L9.25,5.35C8.66,5.59 8.12,5.92 7.63,6.29L5.24,5.33c-0.22,-0.08 -0.47,0 -0.59,0.22L2.74,8.87C2.62,9.08 2.66,9.34 2.86,9.48l2.03,1.58C4.84,11.36 4.8,11.69 4.8,12s0.02,0.64 0.07,0.94l-2.03,1.58c-0.18,0.14 -0.23,0.41 -0.12,0.61l1.92,3.32c0.12,0.22 0.37,0.29 0.59,0.22l2.39,-0.96c0.5,0.38 1.03,0.7 1.62,0.94l0.36,2.54c0.05,0.24 0.24,0.41 0.48,0.41h3.84c0.24,0 0.44,-0.17 0.47,-0.41l0.36,-2.54c0.59,-0.24 1.13,-0.56 1.62,-0.94l2.39,0.96c0.22,0.08 0.47,0 0.59,-0.22l1.92,-3.32c0.12,-0.22 0.07,-0.47 -0.12,-0.61L19.14,12.94zM12,15.6c-1.98,0 -3.6,-1.62 -3.6,-3.6s1.62,-3.6 3.6,-3.6s3.6,1.62 3.6,3.6S13.98,15.6 12,15.6z"/></vector>''',
"ic_arrow_back.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M20,11H7.83l5.59,-5.59L12,4l-8,8l8,8l1.41,-1.41L7.83,13H20v-2z"/></vector>''',
"ic_search.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M15.5,14h-0.79l-0.28,-0.27C15.41,12.59 16,11.11 16,9.5 16,5.91 13.09,3 9.5,3S3,5.91 3,9.5 5.91,16 9.5,16c1.61,0 3.09,-0.59 4.23,-1.57l0.27,0.28v0.79l5,4.99L20.49,19l-4.99,-5zM9.5,14C7.01,14 5,11.99 5,9.5S7.01,5 9.5,5 14,7.01 14,9.5 11.99,14 9.5,14z"/></vector>''',
"ic_cursor_msi.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#E60012" android:strokeColor="#FFFFFF" android:strokeWidth="1.2" android:pathData="M4,2 L4,20 L9.5,14.5 L13.5,22 L16.5,20 L12.5,12.5 L20,12.5 Z"/></vector>''',
"ic_shizuku.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M7,2v11h3v9l7,-12h-4l4,-8z"/></vector>''',
"ic_wasd.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M11,2h2v4h-2zM11,6h2v4h-2zM7,6h2v4H7zM15,6h2v4h-2zM11,10h2v4h-2z"/></vector>''',
"ic_target.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#E60012" android:pathData="M12,2L14,9L21,9L15.5,13.5L17.5,21L12,16.5L6.5,21L8.5,13.5L3,9L10,9Z"/></vector>''',
"ic_free_look.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,5C7,5 2.73,8.11 1,12.5c1.73,4.39 6,7.5 11,7.5s9.27,-3.11 11,-7.5C21.27,8.11 17,5 12,5zM12,17c-2.76,0 -5,-2.24 -5,-5s2.24,-5 5,-5s5,2.24 5,5S14.76,17 12,17zM12,9.5c-1.38,0 -2.5,1.12 -2.5,2.5s1.12,2.5 2.5,2.5s2.5,-1.12 2.5,-2.5S13.38,9.5 12,9.5zM20.5,6.5L17,3v7z"/></vector>''',
"ic_swipe.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M14.5,4.5l2.04,2.04L13.84,9.24 12.36,8.16 8.17,4.5 12.36,0.84 13.84,-0.24 16.54,1.56Z M12,10 L8,14 L10,16 L14,12 Z M2,12 L18,12 L18,14 L2,14 Z"/></vector>''',
"ic_dpad.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M9,3h6v6h6v6h-6v6H9v-6H3V9h6z"/></vector>''',
"ic_turbo.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,2L4.5,20.29l0.71,0.71L12,18l6.79,3 0.71,-0.71z"/></vector>''',
"ic_macro.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M3,5h18v3H3zM3,10.5h18v3H3zM3,16h12v3H3z"/></vector>''',
"ic_import.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M19,9h-4V3H9v6H5l7,7 7,-7zM5,18v2h14v-2H5z"/></vector>''',
"ic_export.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M9,16h6v-6h4l-7,-7 -7,7h4zM5,18h14v2H5z"/></vector>''',
"ic_save.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M17,3H5c-1.11,0 -2,0.9 -2,2v14c0,1.1 0.89,2 2,2h14c1.1,0 2,-0.9 2,-2V7l-4,-4zM12,19c-1.66,0 -3,-1.34 -3,-3s1.34,-3 3,-3s3,1.34 3,3S13.66,19 12,19zM15,9H5V5h10v4z"/></vector>''',
"ic_profile.xml": '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFF" android:pathData="M12,12c2.21,0 4,-1.79 4,-4s-1.79,-4 -4,-4s-4,1.79 -4,4S9.79,12 12,12zM12,14c-2.67,0 -8,1.34 -8,4v2h16v-2C20,15.34 14.67,14 12,14z"/></vector>''',
}
for name, xml in VECTORS.items():
    write(DRAWABLE / name, xml)

# ============================================================
# 5) SHAPES / BACKGROUNDS
# ============================================================
SHAPES = {
"bg_header.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><solid android:color="#141419"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_bottom_bar.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><solid android:color="#0F0F14"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_pill_gray.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="50dp"/><solid android:color="#141419"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_pill_green.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="50dp"/><solid android:color="#0E2A1C"/><stroke android:width="1dp" android:color="#00E676"/></shape>''',
"bg_pill_red.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="50dp"/><solid android:color="#E60012"/><stroke android:width="1dp" android:color="#FF1E32"/></shape>''',
"bg_pill_red_active.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="50dp"/><solid android:color="#0E2A1C"/><stroke android:width="1dp" android:color="#00E676"/></shape>''',
"bg_card_icon.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="18dp"/><solid android:color="#00000000"/></shape>''',
"bg_card_gradient.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="16dp"/><gradient android:angle="270" android:startColor="#00000000" android:centerColor="#66000000" android:endColor="#D909090C" android:type="linear"/></shape>''',
"bg_search_box.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="12dp"/><solid android:color="#1A1A22"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_start_button.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="10dp"/><solid android:color="#E60012"/></shape>''',
"bg_tab_active.xml": '''<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:gravity="bottom"><shape android:shape="rectangle"><size android:height="3dp"/><solid android:color="#E60012"/></shape></item></layer-list>''',
"bg_tab_inactive.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><solid android:color="#00000000"/></shape>''',
"bg_dialog.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="18dp"/><solid android:color="#09090C"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_item_app.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="10dp"/><solid android:color="#141419"/></shape>''',
"bg_splash_progress.xml": '''<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:id="@android:id/background"><shape android:shape="rectangle"><corners android:radius="6dp"/><solid android:color="#1A1A22"/></shape></item><item android:id="@android:id/progress"><clip><shape android:shape="rectangle"><corners android:radius="6dp"/><solid android:color="#E60012"/></shape></clip></item></layer-list>''',
"bg_panel_card.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="14dp"/><solid android:color="#141419"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_seekbar_track.xml": '''<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:id="@android:id/background"><shape android:shape="rectangle"><corners android:radius="4dp"/><solid android:color="#1A1A22"/></shape></item><item android:id="@android:id/progress"><clip><shape android:shape="rectangle"><corners android:radius="4dp"/><solid android:color="#E60012"/></shape></clip></item></layer-list>''',
"bg_dock.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="20dp"/><solid android:color="#E6111115"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_dock_btn.xml": '''<selector xmlns:android="http://schemas.android.com/apk/res/android"><item android:state_pressed="true"><shape android:shape="rectangle"><corners android:radius="10dp"/><solid android:color="#33E60012"/></shape></item><item><shape android:shape="rectangle"><corners android:radius="10dp"/><solid android:color="#00000000"/></shape></item></selector>''',
"bg_modal.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="14dp"/><solid android:color="#0F0F14"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_modal_title.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:topLeftRadius="14dp" android:topRightRadius="14dp"/><solid android:color="#141419"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_mode_toast.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="50dp"/><solid android:color="#CC0F0F14"/><stroke android:width="1dp" android:color="#252530"/></shape>''',
"bg_close_btn.xml": '''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval"><solid android:color="#E60012"/></shape>''',
}
for name, xml in SHAPES.items():
    write(DRAWABLE / name, xml)

# ============================================================
# 6) LAYOUTS
# ============================================================
write(LAYOUT / "activity_splash.xml", '''<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/msi_bg">

    <LinearLayout
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:gravity="center"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintBottom_toBottomOf="parent"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintEnd_toEndOf="parent">

        <ImageView
            android:id="@+id/imgLogo"
            android:layout_width="120dp"
            android:layout_height="120dp"
            android:src="@drawable/ic_logo_msi"/>

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="18dp"
            android:text="Vnz Mouse Pro"
            android:textColor="@color/msi_text"
            android:textStyle="bold"
            android:textSize="26sp"
            android:letterSpacing="0.05"/>

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="By Vnz · Powered by MSI Engine"
            android:textColor="@color/msi_text_dim"
            android:textSize="12sp"
            android:layout_marginTop="4dp"/>

        <ProgressBar
            android:id="@+id/progress"
            style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="320dp"
            android:layout_height="8dp"
            android:layout_marginTop="40dp"
            android:progressDrawable="@drawable/bg_splash_progress"
            android:progress="0"
            android:max="100"/>

        <TextView
            android:id="@+id/txtStatus"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="14dp"
            android:text="@string/vnz_splash_status1"
            android:textColor="@color/msi_text_dim"
            android:textSize="11sp"
            android:letterSpacing="0.1"/>
    </LinearLayout>
</androidx.constraintlayout.widget.ConstraintLayout>
''')

write(LAYOUT / "activity_main.xml", '''<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/msi_bg">

    <LinearLayout
        android:id="@+id/headerBar"
        android:layout_width="match_parent"
        android:layout_height="56dp"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:paddingHorizontal="16dp"
        android:background="@drawable/bg_header"
        app:layout_constraintTop_toTopOf="parent">

        <ImageView
            android:id="@+id/imgLogo"
            android:layout_width="34dp"
            android:layout_height="34dp"
            android:src="@drawable/ic_logo_msi"/>

        <LinearLayout
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:layout_marginStart="10dp">

            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:gravity="center_vertical">
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="@string/vnz_app_title"
                    android:textColor="@color/msi_text"
                    android:textStyle="bold"
                    android:textSize="15sp"
                    android:letterSpacing="0.02"/>
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="8dp"
                    android:text="@string/vnz_by"
                    android:textColor="@color/msi_text_dim"
                    android:textSize="10sp"/>
            </LinearLayout>

            <TextView
                android:id="@+id/btnAddGame"
                android:layout_width="wrap_content"
                android:layout_height="22dp"
                android:layout_marginTop="2dp"
                android:paddingHorizontal="10dp"
                android:background="@drawable/bg_pill_red"
                android:text="@string/vnz_add_game"
                android:textColor="#FFFFFF"
                android:textSize="10sp"
                android:textStyle="bold"
                android:gravity="center"
                android:clickable="true"
                android:focusable="true"/>
        </LinearLayout>

        <View
            android:layout_width="0dp"
            android:layout_height="1dp"
            android:layout_weight="1"/>

        <LinearLayout
            android:id="@+id/badgeMouse"
            android:layout_width="wrap_content"
            android:layout_height="30dp"
            android:orientation="horizontal"
            android:gravity="center_vertical"
            android:paddingHorizontal="10dp"
            android:background="@drawable/bg_pill_gray">
            <ImageView
                android:layout_width="14dp"
                android:layout_height="14dp"
                android:src="@drawable/ic_mouse"
                android:tint="@color/msi_gray"/>
            <TextView
                android:id="@+id/txtMouseStatus"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="6dp"
                android:text="@string/vnz_not_connected"
                android:textColor="@color/msi_gray"
                android:textSize="10sp"
                android:textStyle="bold"/>
        </LinearLayout>

        <LinearLayout
            android:id="@+id/badgeKeyboard"
            android:layout_width="wrap_content"
            android:layout_height="30dp"
            android:orientation="horizontal"
            android:gravity="center_vertical"
            android:paddingHorizontal="10dp"
            android:layout_marginStart="8dp"
            android:background="@drawable/bg_pill_gray">
            <ImageView
                android:layout_width="14dp"
                android:layout_height="14dp"
                android:src="@drawable/ic_keyboard"
                android:tint="@color/msi_gray"/>
            <TextView
                android:id="@+id/txtKeyboardStatus"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="6dp"
                android:text="@string/vnz_not_connected"
                android:textColor="@color/msi_gray"
                android:textSize="10sp"
                android:textStyle="bold"/>
        </LinearLayout>

        <TextView
            android:id="@+id/badgeShizuku"
            android:layout_width="wrap_content"
            android:layout_height="32dp"
            android:layout_marginStart="10dp"
            android:paddingHorizontal="14dp"
            android:background="@drawable/bg_pill_red"
            android:text="@string/vnz_activate"
            android:textColor="#FFFFFF"
            android:textStyle="bold"
            android:textSize="11sp"
            android:gravity="center"
            android:clickable="true"
            android:focusable="true"/>
    </LinearLayout>

    <!-- CONTEÚDO CENTRAL: alterna entre Estante / Controls / Engine -->
    <FrameLayout
        android:id="@+id/centerArea"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        app:layout_constraintTop_toBottomOf="@id/headerBar"
        app:layout_constraintBottom_toTopOf="@id/bottomBar">

        <!-- TAB 1: Estante -->
        <androidx.recyclerview.widget.RecyclerView
            android:id="@+id/gameRecycler"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:clipToPadding="false"
            android:paddingHorizontal="24dp"
            android:paddingVertical="16dp"
            android:scrollbars="none"/>

        <TextView
            android:id="@+id/txtEmpty"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="@string/vnz_empty_library"
            android:textColor="@color/msi_text_dim"
            android:textSize="13sp"
            android:gravity="center"
            android:visibility="gone"
            android:layout_gravity="center"/>

        <!-- TAB 2: Controls & Macros -->
        <ScrollView
            android:id="@+id/controlsPanel"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:padding="20dp"
            android:visibility="gone">
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical">

                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="Pre-Configuration (applied to all games)"
                    android:textColor="@color/msi_text"
                    android:textStyle="bold"
                    android:textSize="15sp"/>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:background="@drawable/bg_panel_card"
                    android:padding="16dp"
                    android:layout_marginTop="12dp">

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Sensitivity X" android:textColor="@color/msi_text_dim" android:textSize="12sp"/>
                    <SeekBar android:id="@+id/skSensX" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="200" android:progress="100"/>
                    <TextView android:id="@+id/txtSensX" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="1.00x" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Sensitivity Y" android:textColor="@color/msi_text_dim" android:textSize="12sp" android:layout_marginTop="14dp"/>
                    <SeekBar android:id="@+id/skSensY" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="200" android:progress="100"/>
                    <TextView android:id="@+id/txtSensY" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="1.00x" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Aim Smoothing (Nebula)" android:textColor="@color/msi_text_dim" android:textSize="12sp" android:layout_marginTop="14dp"/>
                    <SeekBar android:id="@+id/skSmooth" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="100" android:progress="0"/>
                    <TextView android:id="@+id/txtSmooth" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="0%" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Anti-Detection Micro Offset (Alpha)" android:textColor="@color/msi_text_dim" android:textSize="12sp" android:layout_marginTop="14dp"/>
                    <SeekBar android:id="@+id/skMicro" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="20" android:progress="0"/>
                    <TextView android:id="@+id/txtMicro" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="0 px" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>
                </LinearLayout>

                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="Macros (outside game)"
                    android:textColor="@color/msi_text"
                    android:textStyle="bold"
                    android:textSize="15sp"
                    android:layout_marginTop="20dp"/>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="horizontal"
                    android:background="@drawable/bg_panel_card"
                    android:padding="14dp"
                    android:layout_marginTop="10dp">
                    <TextView
                        android:layout_width="0dp"
                        android:layout_height="wrap_content"
                        android:layout_weight="1"
                        android:text="Nenhuma macro pré-configurada"
                        android:textColor="@color/msi_text_dim"
                        android:textSize="12sp"/>
                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="30dp"
                        android:paddingHorizontal="14dp"
                        android:background="@drawable/bg_pill_red"
                        android:text="+ Macro"
                        android:textColor="#FFFFFF"
                        android:textStyle="bold"
                        android:textSize="10sp"
                        android:gravity="center"/>
                </LinearLayout>
            </LinearLayout>
        </ScrollView>

        <!-- TAB 3: Engine Settings -->
        <ScrollView
            android:id="@+id/enginePanel"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:padding="20dp"
            android:visibility="gone">
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical">

                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="Engine Settings"
                    android:textColor="@color/msi_text"
                    android:textStyle="bold"
                    android:textSize="15sp"/>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:background="@drawable/bg_panel_card"
                    android:padding="16dp"
                    android:layout_marginTop="12dp">

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Polling Rate / Response" android:textColor="@color/msi_text_dim" android:textSize="12sp"/>
                    <SeekBar android:id="@+id/skPolling" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="100" android:progress="80"/>
                    <TextView android:id="@+id/txtPolling" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="High" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="HUD Opacity (default)" android:textColor="@color/msi_text_dim" android:textSize="12sp" android:layout_marginTop="14dp"/>
                    <SeekBar android:id="@+id/skOpacity" android:layout_width="match_parent" android:layout_height="wrap_content" android:progressDrawable="@drawable/bg_seekbar_track" android:max="100" android:progress="70"/>
                    <TextView android:id="@+id/txtOpacity" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="70%" android:textColor="@color/msi_red_neon" android:textSize="11sp" android:textStyle="bold"/>
                </LinearLayout>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:background="@drawable/bg_panel_card"
                    android:padding="16dp"
                    android:layout_marginTop="12dp">

                    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
                        <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="Raw Input 1:1 (No Accel)" android:textColor="@color/msi_text" android:textSize="13sp"/>
                        <Switch android:id="@+id/swRawInput" android:layout_width="wrap_content" android:layout_height="wrap_content"/>
                    </LinearLayout>

                    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical" android:layout_marginTop="10dp">
                        <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="FPS | Latency Monitor" android:textColor="@color/msi_text" android:textSize="13sp"/>
                        <Switch android:id="@+id/swMonitor" android:layout_width="wrap_content" android:layout_height="wrap_content"/>
                    </LinearLayout>

                    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical" android:layout_marginTop="10dp">
                        <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:text="Sound Feedback (Beep)" android:textColor="@color/msi_text" android:textSize="13sp"/>
                        <Switch android:id="@+id/swSound" android:layout_width="wrap_content" android:layout_height="wrap_content"/>
                    </LinearLayout>
                </LinearLayout>

                <LinearLayout
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:orientation="vertical"
                    android:background="@drawable/bg_panel_card"
                    android:padding="16dp"
                    android:layout_marginTop="12dp">

                    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Shizuku Status" android:textColor="@color/msi_text" android:textStyle="bold" android:textSize="13sp"/>
                    <TextView android:id="@+id/txtShizukuDetail" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="Checking..." android:textColor="@color/msi_text_dim" android:textSize="12sp" android:layout_marginTop="6dp"/>
                </LinearLayout>
            </LinearLayout>
        </ScrollView>
    </FrameLayout>

    <LinearLayout
        android:id="@+id/bottomBar"
        android:layout_width="match_parent"
        android:layout_height="52dp"
        android:orientation="horizontal"
        android:background="@drawable/bg_bottom_bar"
        app:layout_constraintBottom_toBottomOf="parent">

        <LinearLayout
            android:id="@+id/tabStart"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:orientation="horizontal"
            android:gravity="center"
            android:clickable="true"
            android:focusable="true"
            android:background="@drawable/bg_tab_active">
            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_gamepad" android:tint="@color/msi_red_neon"/>
            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginStart="8dp" android:text="@string/vnz_tab_start" android:textColor="@color/msi_text" android:textStyle="bold" android:textSize="12sp"/>
        </LinearLayout>

        <LinearLayout
            android:id="@+id/tabControls"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:orientation="horizontal"
            android:gravity="center"
            android:clickable="true"
            android:focusable="true"
            android:background="@drawable/bg_tab_inactive">
            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_crosshair" android:tint="@color/msi_text_dim"/>
            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginStart="8dp" android:text="@string/vnz_tab_controls" android:textColor="@color/msi_text_dim" android:textSize="12sp"/>
        </LinearLayout>

        <LinearLayout
            android:id="@+id/tabEngine"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:orientation="horizontal"
            android:gravity="center"
            android:clickable="true"
            android:focusable="true"
            android:background="@drawable/bg_tab_inactive">
            <ImageView android:layout_width="18dp" android:layout_height="18dp" android:src="@drawable/ic_mouse" android:tint="@color/msi_text_dim"/>
            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginStart="8dp" android:text="@string/vnz_tab_engine" android:textColor="@color/msi_text_dim" android:textSize="12sp"/>
        </LinearLayout>
    </LinearLayout>
</androidx.constraintlayout.widget.ConstraintLayout>
''')

write(LAYOUT / "item_game.xml", '''<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="185dp"
    android:layout_height="235dp"
    android:layout_marginEnd="16dp"
    android:background="@color/msi_card"
    android:clipToOutline="true">

    <ImageView android:id="@+id/imgBg"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:scaleType="centerCrop" android:alpha="0.30"/>

    <View android:layout_width="match_parent" android:layout_height="match_parent"
        android:background="@drawable/bg_card_gradient"/>

    <LinearLayout
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:orientation="vertical" android:gravity="center_horizontal" android:padding="14dp">

        <ImageView android:id="@+id/imgIcon"
            android:layout_width="78dp" android:layout_height="78dp" android:layout_marginTop="12dp"
            android:background="@drawable/bg_card_icon"/>

        <TextView android:id="@+id/txtName"
            android:layout_width="match_parent" android:layout_height="wrap_content"
            android:layout_marginTop="14dp" android:gravity="center" android:maxLines="2"
            android:ellipsize="end" android:textColor="@color/msi_text"
            android:textStyle="bold" android:textSize="14sp"/>

        <View android:layout_width="0dp" android:layout_height="0dp" android:layout_weight="1"/>

        <TextView android:id="@+id/btnStart"
            android:layout_width="match_parent" android:layout_height="40dp"
            android:background="@drawable/bg_start_button" android:text="@string/vnz_start_game"
            android:textColor="#FFFFFF" android:textStyle="bold" android:textSize="13sp"
            android:gravity="center" android:clickable="true" android:focusable="true"/>
    </LinearLayout>
</FrameLayout>
''')

write(LAYOUT / "item_app.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:padding="10dp"
    android:layout_marginBottom="6dp"
    android:background="@drawable/bg_item_app">

    <ImageView android:id="@+id/imgAppIcon"
        android:layout_width="44dp" android:layout_height="44dp"/>

    <LinearLayout
        android:layout_width="0dp" android:layout_height="wrap_content"
        android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
        <TextView android:id="@+id/txtAppLabel"
            android:layout_width="match_parent" android:layout_height="wrap_content"
            android:textColor="@color/msi_text" android:textStyle="bold" android:textSize="13sp"
            android:maxLines="1" android:ellipsize="end"/>
        <TextView android:id="@+id/txtAppPkg"
            android:layout_width="match_parent" android:layout_height="wrap_content"
            android:textColor="@color/msi_text_dim" android:textSize="10sp"
            android:maxLines="1" android:ellipsize="end"/>
    </LinearLayout>

    <TextView android:id="@+id/btnToggle"
        android:layout_width="wrap_content" android:layout_height="32dp"
        android:paddingHorizontal="14dp" android:gravity="center"
        android:background="@drawable/bg_pill_red"
        android:text="@string/vnz_add" android:textColor="#FFFFFF"
        android:textStyle="bold" android:textSize="10sp"
        android:clickable="true" android:focusable="true"/>
</LinearLayout>
''')

write(LAYOUT / "dialog_add_game.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:padding="14dp"
    android:background="@drawable/bg_dialog">

    <TextView
        android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="@string/vnz_dialog_title" android:textColor="@color/msi_text"
        android:textStyle="bold" android:textSize="16sp" android:paddingBottom="10dp"/>

    <EditText
        android:id="@+id/edtSearch"
        android:layout_width="match_parent" android:layout_height="44dp"
        android:background="@drawable/bg_search_box" android:paddingHorizontal="14dp"
        android:hint="@string/vnz_search_hint" android:textColorHint="@color/msi_gray"
        android:textColor="@color/msi_text" android:textSize="13sp"
        android:singleLine="true" android:inputType="text"/>

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/appsRecycler"
        android:layout_width="match_parent" android:layout_height="0dp"
        android:layout_marginTop="10dp" android:layout_weight="1"
        android:minHeight="320dp"/>
</LinearLayout>
''')

# ============================================================
# 7) KOTLIN — PrefsHelper (base para todo o projeto)
# ============================================================
write(JAVA_DIR / "PrefsHelper.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.content.SharedPreferences
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken

/**
 * Armazenamento centralizado: biblioteca de jogos, perfis por packageName
 * e engine settings (sensibilidade, opacidade, etc).
 */
object PrefsHelper {
    private const val NAME = "vnz_full_prefs"
    private const val K_LIBRARY = "game_library"
    private const val K_LAST_PKG = "last_package"
    private const val K_PROFILES = "profiles_json_map"
    private const val K_SENS_X = "sens_x"
    private const val K_SENS_Y = "sens_y"
    private const val K_SMOOTH = "smooth"
    private const val K_MICRO = "micro_offset"
    private const val K_POLLING = "polling"
    private const val K_OPACITY = "hud_opacity"
    private const val K_RAW_INPUT = "raw_input"
    private const val K_MONITOR = "monitor_enabled"
    private const val K_SOUND = "sound_feedback"

    private lateinit var p: SharedPreferences
    private val gson = Gson()

    fun init(ctx: Context) {
        if (!::p.isInitialized) p = ctx.applicationContext.getSharedPreferences(NAME, Context.MODE_PRIVATE)
    }

    fun getString(key: String, def: String = ""): String = p.getString(key, def) ?: def
    fun putString(key: String, v: String) = p.edit().putString(key, v).apply()
    fun getInt(key: String, def: Int = 0): Int = p.getInt(key, def)
    fun putInt(key: String, v: Int) = p.edit().putInt(key, v).apply()
    fun getBool(key: String, def: Boolean = false): Boolean = p.getBoolean(key, def)
    fun putBool(key: String, v: Boolean) = p.edit().putBoolean(key, v).apply()

    // ---- Library ----
    fun getLibrary(): MutableList<String> {
        val json = getString(K_LIBRARY, "[]")
        return try {
            val t = object : TypeToken<List<String>>() {}.type
            (gson.fromJson<MutableList<String>>(json, t)) ?: mutableListOf()
        } catch (_: Throwable) { mutableListOf() }
    }
    fun setLibrary(lib: List<String>) = putString(K_LIBRARY, gson.toJson(lib))

    // ---- Last package ----
    fun setLastPackage(pkg: String) = putString(K_LAST_PKG, pkg)
    fun getLastPackage(): String = getString(K_LAST_PKG, "")

    // ---- Profiles JSON map (pkg -> profile json) ----
    fun getProfiles(): MutableMap<String, String> {
        val json = getString(K_PROFILES, "{}")
        return try {
            val t = object : TypeToken<Map<String, String>>() {}.type
            (gson.fromJson<MutableMap<String, String>>(json, t)) ?: mutableMapOf()
        } catch (_: Throwable) { mutableMapOf() }
    }
    fun setProfiles(map: Map<String, String>) = putString(K_PROFILES, gson.toJson(map))
    fun getProfileJson(pkg: String): String? = getProfiles()[pkg]
    fun setProfileJson(pkg: String, json: String) {
        val map = getProfiles(); map[pkg] = json; setProfiles(map)
    }

    // ---- Sensitivities ----
    var sensX: Float
        get() = p.getFloat(K_SENS_X, 1f)
        set(v) = p.edit().putFloat(K_SENS_X, v).apply()
    var sensY: Float
        get() = p.getFloat(K_SENS_Y, 1f)
        set(v) = p.edit().putFloat(K_SENS_Y, v).apply()
    var smoothing: Int
        get() = getInt(K_SMOOTH, 0)
        set(v) = putInt(K_SMOOTH, v)
    var microOffset: Int
        get() = getInt(K_MICRO, 0)
        set(v) = putInt(K_MICRO, v)
    var polling: Int
        get() = getInt(K_POLLING, 80)
        set(v) = putInt(K_POLLING, v)
    var hudOpacity: Int
        get() = getInt(K_OPACITY, 70)
        set(v) = putInt(K_OPACITY, v)
    var rawInput: Boolean
        get() = getBool(K_RAW_INPUT, true)
        set(v) = putBool(K_RAW_INPUT, v)
    var monitorEnabled: Boolean
        get() = getBool(K_MONITOR, false)
        set(v) = putBool(K_MONITOR, v)
    var soundFeedback: Boolean
        get() = getBool(K_SOUND, false)
        set(v) = putBool(K_SOUND, v)
}
'''))

# ============================================================
# 8) KOTLIN — ShizukuHelper
# ============================================================
write(JAVA_DIR / "ShizukuHelper.kt", tpl('''package __PACKAGE__

import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import rikka.shizuku.Shizuku

object ShizukuHelper {
    private const val REQUEST_CODE = 1001
    private var pending: ((Boolean) -> Unit)? = null
    private var listenerOn = false

    private val listener = Shizuku.OnRequestPermissionResultListener { code, result ->
        if (code == REQUEST_CODE) {
            pending?.invoke(result == PackageManager.PERMISSION_GRANTED)
            pending = null
        }
    }

    fun isAvailable(): Boolean = try { Shizuku.pingBinder() } catch (_: Throwable) { false }

    fun hasPermission(): Boolean = try {
        isAvailable() && Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED
    } catch (_: Throwable) { false }

    fun ensureListener() {
        if (listenerOn) return
        try { Shizuku.addRequestPermissionResultListener(listener); listenerOn = true } catch (_: Throwable) {}
    }

    fun requestPermission(cb: (Boolean) -> Unit) {
        pending = cb
        ensureListener()
        try { Shizuku.requestPermission(REQUEST_CODE) } catch (_: Throwable) { cb(false) }
    }

    fun hasOverlay(a: Activity): Boolean = Settings.canDrawOverlays(a)

    fun openOverlaySettings(a: Activity) {
        try {
            a.startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:${a.packageName}")))
        } catch (_: Throwable) {}
    }
}
'''))

# ============================================================
# 9) KOTLIN — InputDeviceMonitor
# ============================================================
write(JAVA_DIR / "InputDeviceMonitor.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.hardware.input.InputManager
import android.os.Handler
import android.os.Looper
import android.view.InputDevice

class InputDeviceMonitor(
    context: Context,
    private val onChange: (hasMouse: Boolean, hasKeyboard: Boolean) -> Unit
) : InputManager.InputDeviceListener {

    private val im = context.getSystemService(Context.INPUT_SERVICE) as InputManager
    private val handler = Handler(Looper.getMainLooper())

    fun start() {
        try { im.registerInputDeviceListener(this, handler) } catch (_: Throwable) {}
        notifyNow()
    }
    fun stop() { try { im.unregisterInputDeviceListener(this) } catch (_: Throwable) {} }

    private fun notifyNow() {
        var hasMouse = false; var hasKeyboard = false
        try {
            for (id in im.inputDeviceIds) {
                val d = im.getInputDevice(id) ?: continue
                val src = d.sources
                if (src and InputDevice.SOURCE_MOUSE == InputDevice.SOURCE_MOUSE) hasMouse = true
                if (src and InputDevice.SOURCE_KEYBOARD == InputDevice.SOURCE_KEYBOARD) hasKeyboard = true
                if (d.keyboardType == InputDevice.KEYBOARD_TYPE_ALPHABETIC) hasKeyboard = true
            }
        } catch (_: Throwable) {}
        onChange(hasMouse, hasKeyboard)
    }

    override fun onInputDeviceAdded(deviceId: Int) = notifyNow()
    override fun onInputDeviceRemoved(deviceId: Int) = notifyNow()
    override fun onInputDeviceChanged(deviceId: Int) = notifyNow()
}
'''))

# ============================================================
# 10) KOTLIN — GameAdapter
# ============================================================
write(JAVA_DIR / "GameAdapter.kt", tpl('''package __PACKAGE__

import android.content.Context
import android.content.pm.PackageManager
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

data class GameItem(val packageName: String, val label: String)

class GameAdapter(
    private val context: Context,
    private val items: MutableList<GameItem>,
    private val onStart: (GameItem) -> Unit
) : RecyclerView.Adapter<GameAdapter.VH>() {

    private val pm: PackageManager = context.packageManager

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val imgBg: ImageView = v.findViewById(R.id.imgBg)
        val imgIcon: ImageView = v.findViewById(R.id.imgIcon)
        val txtName: TextView = v.findViewById(R.id.txtName)
        val btnStart: TextView = v.findViewById(R.id.btnStart)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context).inflate(R.layout.item_game, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val g = items[position]
        h.txtName.text = g.label
        try {
            val icon = pm.getApplicationIcon(g.packageName)
            h.imgIcon.setImageDrawable(icon)
            h.imgBg.setImageDrawable(icon)
        } catch (_: Throwable) {
            h.imgIcon.setImageResource(R.drawable.ic_gamepad)
            h.imgBg.setImageResource(R.drawable.ic_gamepad)
        }
        h.btnStart.setOnClickListener { onStart(g) }
    }

    fun submit(list: List<GameItem>) {
        items.clear(); items.addAll(list); notifyDataSetChanged()
    }
}
'''))

# ============================================================
# 11) KOTLIN — AppListAdapter
# ============================================================
write(JAVA_DIR / "AppListAdapter.kt", tpl('''package __PACKAGE__

import android.content.pm.PackageManager
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

data class InstalledApp(val packageName: String, val label: String)

class AppListAdapter(
    private val pm: PackageManager,
    private var items: List<InstalledApp>,
    private val isInLibrary: (String) -> Boolean,
    private val onToggle: (InstalledApp, Boolean) -> Unit
) : RecyclerView.Adapter<AppListAdapter.VH>() {

    private var full: List<InstalledApp> = items

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val icon: ImageView = v.findViewById(R.id.imgAppIcon)
        val label: TextView = v.findViewById(R.id.txtAppLabel)
        val pkg: TextView = v.findViewById(R.id.txtAppPkg)
        val toggle: TextView = v.findViewById(R.id.btnToggle)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context).inflate(R.layout.item_app, parent, false)
        return VH(v)
    }
    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, position: Int) {
        val a = items[position]
        h.label.text = a.label
        h.pkg.text = a.packageName
        try { h.icon.setImageDrawable(pm.getApplicationIcon(a.packageName)) }
        catch (_: Throwable) { h.icon.setImageResource(R.drawable.ic_gamepad) }

        val inLib = isInLibrary(a.packageName)
        if (inLib) {
            h.toggle.text = "REMOVE"
            h.toggle.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            h.toggle.text = "ADD"
            h.toggle.setBackgroundResource(R.drawable.bg_pill_red)
        }
        h.toggle.setOnClickListener { onToggle(a, !inLib) }
    }

    fun filter(q: String) {
        items = if (q.isBlank()) full else full.filter {
            it.label.contains(q, true) || it.packageName.contains(q, true)
        }
        notifyDataSetChanged()
    }

    fun setData(list: List<InstalledApp>) { full = list; items = list; notifyDataSetChanged() }
}
'''))

# ============================================================
# 12) KOTLIN — SplashActivity (boot MSI 1.2s)
# ============================================================
write(JAVA_DIR / "SplashActivity.kt", tpl('''package __PACKAGE__

import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Window
import android.view.WindowManager
import android.view.animation.AlphaAnimation
import android.widget.ImageView
import android.widget.ProgressBar
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class SplashActivity : AppCompatActivity() {

    private val handler = Handler(Looper.getMainLooper())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestWindowFeature(Window.FEATURE_NO_TITLE)
        window.setFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        setContentView(R.layout.activity_splash)

        PrefsHelper.init(this)

        val logo = findViewById<ImageView>(R.id.imgLogo)
        val progress = findViewById<ProgressBar>(R.id.progress)
        val txtStatus = findViewById<TextView>(R.id.txtStatus)

        val anim = AlphaAnimation(0f, 1f).apply { duration = 400; fillAfter = true }
        logo.startAnimation(anim)

        val steps = listOf(
            Triple(0, 35, R.string.vnz_splash_status1),
            Triple(35, 72, R.string.vnz_splash_status2),
            Triple(72, 100, R.string.vnz_splash_status3),
            Triple(100, 100, R.string.vnz_splash_status4)
        )
        val stepMs = 300L

        for ((idx, s) in steps.withIndex()) {
            val delay = stepMs * idx
            handler.postDelayed({
                progress.progress = s.second
                txtStatus.setText(s.third)
            }, delay)
        }

        handler.postDelayed({
            startActivity(Intent(this, MainActivity::class.java))
            finish()
        }, 1250L)
    }

    override fun onDestroy() {
        handler.removeCallbacksAndMessages(null)
        super.onDestroy()
    }
}
'''))

# ============================================================
# 13) KOTLIN — MainActivity
# ============================================================
write(JAVA_DIR / "MainActivity.kt", tpl('''package __PACKAGE__

import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.Editable
import android.text.TextWatcher
import android.view.LayoutInflater
import android.view.View
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import rikka.shizuku.Shizuku

class MainActivity : AppCompatActivity() {

    private lateinit var inputMonitor: InputDeviceMonitor
    private lateinit var gameAdapter: GameAdapter
    private val handler = Handler(Looper.getMainLooper())

    // Header
    private lateinit var txtMouse: TextView
    private lateinit var txtKeyboard: TextView
    private lateinit var badgeMouse: LinearLayout
    private lateinit var badgeKeyboard: LinearLayout
    private lateinit var badgeShizuku: TextView

    // Center
    private lateinit var gameRecycler: RecyclerView
    private lateinit var txtEmpty: TextView
    private lateinit var controlsPanel: View
    private lateinit var enginePanel: View

    // Tabs
    private lateinit var tabStart: LinearLayout
    private lateinit var tabControls: LinearLayout
    private lateinit var tabEngine: LinearLayout

    // Engine widgets
    private lateinit var txtShizukuDetail: TextView

    private val shizukuTick = object : Runnable {
        override fun run() {
            refreshShizukuBadge()
            handler.postDelayed(this, 2000)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestWindowFeature(Window.FEATURE_NO_TITLE)
        window.setFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS)
        setContentView(R.layout.activity_main)

        PrefsHelper.init(this)
        bindViews()
        setupRecycler()
        setupHeader()
        setupTabs()
        setupControlsPanel()
        setupEnginePanel()

        inputMonitor = InputDeviceMonitor(this) { m, k -> onInputChanged(m, k) }

        ShizukuHelper.ensureListener()
        refreshShizukuBadge()
        handler.postDelayed(shizukuTick, 2000)

        refreshLibrary()
        showTab(0)
    }

    private fun bindViews() {
        txtMouse         = findViewById(R.id.txtMouseStatus)
        txtKeyboard      = findViewById(R.id.txtKeyboardStatus)
        badgeMouse       = findViewById(R.id.badgeMouse)
        badgeKeyboard    = findViewById(R.id.badgeKeyboard)
        badgeShizuku     = findViewById(R.id.badgeShizuku)
        gameRecycler     = findViewById(R.id.gameRecycler)
        txtEmpty         = findViewById(R.id.txtEmpty)
        controlsPanel    = findViewById(R.id.controlsPanel)
        enginePanel      = findViewById(R.id.enginePanel)
        tabStart         = findViewById(R.id.tabStart)
        tabControls      = findViewById(R.id.tabControls)
        tabEngine        = findViewById(R.id.tabEngine)
        txtShizukuDetail = findViewById(R.id.txtShizukuDetail)
    }

    private fun setupRecycler() {
        gameRecycler.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        gameRecycler.setHasFixedSize(true)
        gameAdapter = GameAdapter(this, mutableListOf()) { game -> launchGame(game) }
        gameRecycler.adapter = gameAdapter
    }

    private fun setupHeader() {
        findViewById<View>(R.id.btnAddGame).setOnClickListener { showAddGameDialog() }
        badgeShizuku.setOnClickListener { onShizukuClicked() }
    }

    private fun setupTabs() {
        tabStart.setOnClickListener { showTab(0) }
        tabControls.setOnClickListener { showTab(1) }
        tabEngine.setOnClickListener { showTab(2) }
    }

    private fun setupControlsPanel() {
        bindSeek(R.id.skSensX, R.id.txtSensX, (PrefsHelper.sensX * 100).toInt()) { p ->
            PrefsHelper.sensX = p / 100f; "${"%.2f".format(p / 100f)}x"
        }
        bindSeek(R.id.skSensY, R.id.txtSensY, (PrefsHelper.sensY * 100).toInt()) { p ->
            PrefsHelper.sensY = p / 100f; "${"%.2f".format(p / 100f)}x"
        }
        bindSeek(R.id.skSmooth, R.id.txtSmooth, PrefsHelper.smoothing) { p ->
            PrefsHelper.smoothing = p; "$p%"
        }
        bindSeek(R.id.skMicro, R.id.txtMicro, PrefsHelper.microOffset) { p ->
            PrefsHelper.microOffset = p; "$p px"
        }
    }

    private fun setupEnginePanel() {
        bindSeek(R.id.skPolling, R.id.txtPolling, PrefsHelper.polling) { p ->
            PrefsHelper.polling = p
            when {
                p < 34 -> "Low"; p < 67 -> "Medium"; else -> "High"
            }
        }
        bindSeek(R.id.skOpacity, R.id.txtOpacity, PrefsHelper.hudOpacity) { p ->
            PrefsHelper.hudOpacity = p; "$p%"
        }
        findViewById<Switch>(R.id.swRawInput).apply {
            isChecked = PrefsHelper.rawInput
            setOnCheckedChangeListener { _, b -> PrefsHelper.rawInput = b }
        }
        findViewById<Switch>(R.id.swMonitor).apply {
            isChecked = PrefsHelper.monitorEnabled
            setOnCheckedChangeListener { _, b -> PrefsHelper.monitorEnabled = b }
        }
        findViewById<Switch>(R.id.swSound).apply {
            isChecked = PrefsHelper.soundFeedback
            setOnCheckedChangeListener { _, b -> PrefsHelper.soundFeedback = b }
        }
    }

    private fun bindSeek(seekId: Int, txtId: Int, initial: Int, onChange: (Int) -> String) {
        val sk = findViewById<SeekBar>(seekId)
        val tx = findViewById<TextView>(txtId)
        sk.progress = initial.coerceIn(0, sk.max)
        tx.text = onChange(sk.progress)
        sk.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, p: Int, fromUser: Boolean) {
                tx.text = onChange(p)
            }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
    }

    private fun showTab(idx: Int) {
        gameRecycler.visibility   = if (idx == 0) View.VISIBLE else View.GONE
        txtEmpty.visibility       = if (idx == 0 && gameAdapter.itemCount == 0) View.VISIBLE else View.GONE
        controlsPanel.visibility  = if (idx == 1) View.VISIBLE else View.GONE
        enginePanel.visibility    = if (idx == 2) View.VISIBLE else View.GONE

        val tabs = listOf(tabStart, tabControls, tabEngine)
        tabs.forEachIndexed { i, tab ->
            tab.setBackgroundResource(if (i == idx) R.drawable.bg_tab_active else R.drawable.bg_tab_inactive)
            val img = tab.getChildAt(0) as android.widget.ImageView
            val tv  = tab.getChildAt(1) as TextView
            if (i == idx) {
                img.setColorFilter(getColor(R.color.msi_red_neon))
                tv.setTextColor(getColor(R.color.msi_text))
                tv.setTypeface(null, android.graphics.Typeface.BOLD)
            } else {
                img.setColorFilter(getColor(R.color.msi_text_dim))
                tv.setTextColor(getColor(R.color.msi_text_dim))
                tv.setTypeface(null, android.graphics.Typeface.NORMAL)
            }
        }
    }

    override fun onResume() {
        super.onResume()
        inputMonitor.start()
        refreshShizukuBadge()
        refreshLibrary()
    }
    override fun onPause() { super.onPause(); inputMonitor.stop() }
    override fun onDestroy() { handler.removeCallbacks(shizukuTick); super.onDestroy() }

    // ---------- INPUT BADGES ----------
    private fun onInputChanged(mouse: Boolean, keyboard: Boolean) {
        if (mouse) {
            txtMouse.text = getString(R.string.vnz_mouse_connected)
            txtMouse.setTextColor(getColor(R.color.msi_green))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtMouse.text = getString(R.string.vnz_not_connected)
            txtMouse.setTextColor(getColor(R.color.msi_gray))
            badgeMouse.setBackgroundResource(R.drawable.bg_pill_gray)
        }
        if (keyboard) {
            txtKeyboard.text = getString(R.string.vnz_keyboard_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_green))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_green)
        } else {
            txtKeyboard.text = getString(R.string.vnz_not_connected)
            txtKeyboard.setTextColor(getColor(R.color.msi_gray))
            badgeKeyboard.setBackgroundResource(R.drawable.bg_pill_gray)
        }
    }

    // ---------- SHIZUKU ----------
    private fun refreshShizukuBadge() {
        val available = ShizukuHelper.isAvailable()
        val granted   = ShizukuHelper.hasPermission()
        val overlay   = ShizukuHelper.hasOverlay(this)
        val active    = available && granted && overlay

        if (active) {
            badgeShizuku.text = "Active \\u2705"
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red_active)
        } else {
            badgeShizuku.text = getString(R.string.vnz_activate)
            badgeShizuku.setBackgroundResource(R.drawable.bg_pill_red)
        }
        txtShizukuDetail.text = buildString {
            append("Shizuku service: ").append(if (available) "running" else "not running")
            append("\\nPermission: ").append(if (granted) "granted" else "denied")
            append("\\nOverlay: ").append(if (overlay) "granted" else "denied")
        }
    }

    private fun onShizukuClicked() {
        if (!ShizukuHelper.hasOverlay(this)) {
            ShizukuHelper.openOverlaySettings(this)
            Toast.makeText(this, "Conceda 'Exibir sobre outros apps'", Toast.LENGTH_LONG).show()
            return
        }
        if (!ShizukuHelper.isAvailable()) {
            Toast.makeText(this, "Instale e abra o Shizuku primeiro", Toast.LENGTH_LONG).show()
            return
        }
        if (!ShizukuHelper.hasPermission()) {
            ShizukuHelper.requestPermission { granted ->
                runOnUiThread {
                    refreshShizukuBadge()
                    Toast.makeText(this, if (granted) "Shizuku ativado" else "Negado",
                        Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    // ---------- LIBRARY ----------
    private fun refreshLibrary() {
        val items = mutableListOf<GameItem>()
        val valid = mutableListOf<String>()
        for (pkg in PrefsHelper.getLibrary()) {
            try {
                val ai = packageManager.getApplicationInfo(pkg, 0)
                val label = packageManager.getApplicationLabel(ai).toString()
                items.add(GameItem(pkg, label))
                valid.add(pkg)
            } catch (_: Throwable) { /* app removido */ }
        }
        if (valid.size != PrefsHelper.getLibrary().size) PrefsHelper.setLibrary(valid)

        gameAdapter.submit(items)
        txtEmpty.visibility = if (items.isEmpty() && gameRecycler.visibility == View.VISIBLE)
            View.VISIBLE else View.GONE
    }

    // ---------- START GAME ----------
    private fun launchGame(game: GameItem) {
        PrefsHelper.setLastPackage(game.packageName)
        // (Parte 2) OverlayService será iniciado aqui
        try {
            val intent = packageManager.getLaunchIntentForPackage(game.packageName)
            if (intent != null) startActivity(intent)
            else Toast.makeText(this, "Não foi possível abrir ${game.label}", Toast.LENGTH_SHORT).show()
        } catch (t: Throwable) {
            Toast.makeText(this, "Erro: ${t.message}", Toast.LENGTH_SHORT).show()
        }
    }

    // ---------- ADD GAME DIALOG ----------
    private fun showAddGameDialog() {
        val v = LayoutInflater.from(this).inflate(R.layout.dialog_add_game, null)
        val dlg = AlertDialog.Builder(this, android.R.style.Theme_Material_Dialog_NoActionBar)
            .setView(v).create()
        dlg.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dlg.show()
        dlg.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.55f).toInt(),
            (resources.displayMetrics.heightPixels * 0.85f).toInt()
        )

        val edt = v.findViewById<EditText>(R.id.edtSearch)
        val rv  = v.findViewById<RecyclerView>(R.id.appsRecycler)
        rv.layoutManager = LinearLayoutManager(this)

        val adapter = AppListAdapter(
            packageManager,
            loadInstalledApps(),
            isInLibrary = { pkg -> PrefsHelper.getLibrary().contains(pkg) },
            onToggle = { app, add ->
                val lib = PrefsHelper.getLibrary()
                if (add) { if (!lib.contains(app.packageName)) lib.add(app.packageName) }
                else lib.remove(app.packageName)
                PrefsHelper.setLibrary(lib)
                refreshLibrary()
                dlg.dismiss()
            }
        )
        rv.adapter = adapter

        edt.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {
                adapter.filter(s?.toString() ?: "")
            }
            override fun afterTextChanged(s: Editable?) {}
        })
    }

    private fun loadInstalledApps(): List<InstalledApp> {
        val pm = packageManager
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val ris = pm.queryIntentActivities(intent, 0)
        val list = mutableListOf<InstalledApp>()
        val seen = mutableSetOf<String>()
        for (ri in ris) {
            val pkg = ri.activityInfo.packageName
            if (pkg == packageName) continue
            if (!seen.add(pkg)) continue
            list.add(InstalledApp(pkg, ri.loadLabel(pm).toString()))
        }
        list.sortBy { it.label.lowercase() }
        return list
    }
}
'''))

# ============================================================
# FIM DA PARTE 1
# ============================================================
print("\\n" + "=" * 60)
print("✅ PARTE 1/2 — HUB + SPLASH + BASE DO PROJETO OK")
print("   Rodou no Termux? Responda 'continue' para a PARTE 2")
print("   (OverlayService + Editor arrastável + ShizukuTouchInjector")
print("   + PointerCapture + Macros + Dock MSI + Modais PC + Cursor)")
print("=" * 60)
