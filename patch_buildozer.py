import buildozer, os, re

target = os.path.join(os.path.dirname(buildozer.__file__), "targets", "android.py")
print("Patching:", target)
with open(target, "r", encoding="utf-8") as f:
    code = f.read()

# Replace the broken pre-release 38.0.0rc2 with stable 37.0.0
code = code.replace("38.0.0rc2", "37.0.0")
code = code.replace("build-tools;38.0.0", "build-tools;37.0.0")

with open(target, "w", encoding="utf-8") as f:
    f.write(code)
print("Successfully patched android.py to 37.0.0")
