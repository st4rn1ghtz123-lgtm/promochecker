import buildozer, os
p = os.path.join(os.path.dirname(buildozer.__file__), "targets", "android.py")
print("Buildozer target:", p)
s = open(p).read()
s = s.replace("38.0.0rc2", "37.0.0").replace("build-tools;38.0.0", "build-tools;37.0.0")
open(p, "w").write(s)
print("Patched 38.0.0rc2 -> 37.0.0")
