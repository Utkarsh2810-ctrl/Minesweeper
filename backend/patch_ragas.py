"""
patch_ragas.py — run once at Docker build time.

Patches a known dead import in ragas/llms/base.py (ChatVertexAI/VertexAI
moved out of langchain_community in newer releases; ragas still imports
the old path). Cannot `import ragas` directly here since that import is
exactly what currently crashes — locate the file via importlib.util.find_spec
instead, which resolves the package location without executing its code.
"""
import importlib.util
import os
import sys

spec = importlib.util.find_spec("ragas")
if spec is None or spec.origin is None:
    print("ragas not found on this interpreter — nothing to patch.")
    sys.exit(0)

path = os.path.join(os.path.dirname(spec.origin), "llms", "base.py")
print("Patching:", path)

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old1 = "from langchain_community.chat_models.vertexai import ChatVertexAI"
new1 = (
    "try:\n"
    "    from langchain_community.chat_models.vertexai import ChatVertexAI\n"
    "except ImportError:\n"
    "    class ChatVertexAI:\n"
    "        pass"
)

old2 = "from langchain_community.llms import VertexAI"
new2 = (
    "try:\n"
    "    from langchain_community.llms import VertexAI\n"
    "except ImportError:\n"
    "    class VertexAI:\n"
    "        pass"
)

found1 = old1 in content
found2 = old2 in content
print("Found line 1:", found1)
print("Found line 2:", found2)

content = content.replace(old1, new1).replace(old2, new2)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Patch complete.")