(function () {
  const container = document.getElementById("drawflow");
  if (!container || typeof Drawflow === "undefined") return;

  const editor = new Drawflow(container);
  editor.reroute = true;
  editor.reroute_fix_curvature = true;
  editor.force_first_input = false;
  editor.start();

  if (window.WORKFLOW_DIAGRAM && Object.keys(window.WORKFLOW_DIAGRAM).length) {
    editor.import(window.WORKFLOW_DIAGRAM);
  }

  let nodeId = 10;
  function nextId() {
    nodeId += 1;
    return nodeId;
  }

  function addNode(className, label, inputs, outputs) {
    const html = `<div class="node-${className}">${label}</div>`;
    const id = nextId();
    editor.addNode(
      className,
      inputs,
      outputs,
      120 + Math.random() * 400,
      80 + Math.random() * 200,
      className,
      { label },
      html
    );
    return id;
  }

  document.getElementById("btn-add-process")?.addEventListener("click", () => {
    addNode("process", "New process step", 1, 1);
  });

  document.getElementById("btn-add-decision")?.addEventListener("click", () => {
    addNode("decision", "Decision?", 1, 2);
  });

  document.getElementById("btn-save")?.addEventListener("click", async () => {
    const status = document.getElementById("save-status");
    const diagram = editor.export();
    const workflowId = window.WORKFLOW_ID;

    try {
      const res = await fetch(`/api/admin/workflows/${workflowId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: workflowId,
          diagram,
        }),
      });
      if (!res.ok) throw new Error("Save failed");
      if (status) {
        status.textContent = "Workflow saved.";
        setTimeout(() => { status.textContent = ""; }, 3000);
      }
    } catch (e) {
      if (status) status.textContent = "Error saving workflow.";
    }
  });
})();
