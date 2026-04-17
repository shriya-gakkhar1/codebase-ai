import re

print("GRAPH MODULE LOADED")

def extract_imports(code: str):
    imports = []

    # JS/TS import syntax
    matches = re.findall(r'import\s+.*?\s+from\s+[\'"](.*?)[\'"]', code or "")
    for match in matches:
        imports.append(match)

    return imports

def build_graph(files):
    graph = []

    for file in files or []:
        imports = extract_imports(file.get("content", ""))
        for imp in imports:
            graph.append({
                "source": file.get("path", ""),
                "target": imp
            })

    return graph