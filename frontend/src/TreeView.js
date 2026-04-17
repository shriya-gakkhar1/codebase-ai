import React, { useEffect, useMemo, useState } from "react";

const sampleTree = {
  name: "frontend",
  type: "folder",
  children: [
    {
      name: "src",
      type: "folder",
      children: [
        {
          name: "App.jsx",
          type: "file",
          children: [
            { name: "AuthGuard()", type: "function" },
            { name: "AdminOnly()", type: "function" }
          ]
        },
        {
          name: "authService.js",
          type: "file",
          children: [
            { name: "login()", type: "function" },
            { name: "signup()", type: "function" }
          ]
        }
      ]
    }
  ]
};

function TreeNode({ node, level = 0, onSelect }) {
  if (node.type === "folder") {
    return <FolderNode node={node} level={level} onSelect={onSelect} />;
  }

  if (node.type === "file") {
    return <FileNode node={node} level={level} onSelect={onSelect} />;
  }

  return <FunctionNode node={node} level={level} onSelect={onSelect} />;
}

function FolderNode({ node, level, onSelect }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="tree-node">
      <button
        className="tree-row folder"
        style={{ paddingLeft: `${level * 18 + 12}px` }}
        onClick={() => setIsOpen((prev) => !prev)}
      >
        <span className="tree-icon" aria-hidden="true" />
        <span className="tree-label">{node.name}</span>
        <span className="tree-meta">{isOpen ? "-" : "+"}</span>
      </button>
      <div className={`tree-children ${isOpen ? "open" : ""}`}>
        {(node.children || []).map((child) => (
          <TreeNode key={`${node.name}-${child.name}`} node={child} level={level + 1} onSelect={onSelect} />
        ))}
      </div>
    </div>
  );
}

function FileNode({ node, level, onSelect }) {
  const [isOpen, setIsOpen] = useState(true);
  const hasFunctions = (node.children || []).length > 0;

  const handleToggle = () => {
    if (hasFunctions) {
      setIsOpen((prev) => !prev);
    }
  };

  return (
    <div className="tree-node">
      <button
        className="tree-row file"
        style={{ paddingLeft: `${level * 18 + 12}px` }}
        onClick={handleToggle}
      >
        <span className="tree-icon" aria-hidden="true" />
        <span className="tree-label">{node.name}</span>
        {hasFunctions && <span className="tree-meta">{isOpen ? "-" : "+"}</span>}
      </button>
      <div className={`tree-children ${isOpen ? "open" : ""}`}>
        {(node.children || []).map((child) => (
          <TreeNode key={`${node.name}-${child.name}`} node={child} level={level + 1} onSelect={onSelect} />
        ))}
      </div>
    </div>
  );
}

function FunctionNode({ node, level, onSelect }) {
  return (
    <button
      className="tree-row fn"
      style={{ paddingLeft: `${level * 18 + 12}px` }}
      onClick={() => onSelect(node)}
    >
      <span className="tree-icon" aria-hidden="true" />
      <span className="tree-label">{node.name}</span>
    </button>
  );
}

function TreeView({ repoUrl, isRepoLoaded }) {
  const [treeData, setTreeData] = useState(sampleTree);
  const [error, setError] = useState("");

  useEffect(() => {
    setTreeData(sampleTree);
  }, []);

  const handleSelect = (node) => {
    console.log("Selected function:", node.name);
  };

  const nodeCount = useMemo(() => {
    let count = 0;
    const walk = (node) => {
      count += 1;
      (node.children || []).forEach(walk);
    };
    walk(treeData);
    return count;
  }, [treeData]);

  return (
    <div className="tree-view">
      <div className="tree-header">
        <div>
          <h3>Codebase Structure</h3>
          <p className="tree-meta">{nodeCount} nodes</p>
        </div>
        {!isRepoLoaded && <span className="status warn">Load a repo to fetch structure</span>}
      </div>

      {error && <div className="status error">{error}</div>}

      <div className="tree-canvas">
        <TreeNode node={treeData} onSelect={handleSelect} />
      </div>
    </div>
  );
}

export default TreeView;
export { TreeNode, FolderNode, FileNode, FunctionNode };
