

---
<center>
<img src="images/logo-poster-transparent.png" width=400px style="opacity:0.8">
</center>


# Project Description

camera_tool

## Observe–Reason–Act: MCP + Camera Tool

```mermaid
flowchart LR
  O["observe\nperceive input\nor context"] --> R["reason\nplan a set\ntasks/actions"] --> A["act\ninvoke the tool\ninternally do something"]

  subgraph S["Example Tool Use Case: MCP + Camera Tool"]
    Q1["a) How many people are in the living room?"]
    Q2["b) Who are they?"]
    T["Relevant models/tools:\n• DeepFace\n• Llava"]
  end

  R -.-> Q1
  R -.-> Q2
  A -.-> T

  style S fill:#fff,stroke:#333,stroke-dasharray: 5 5,rx:6,ry:6
```

### CLI Quickstart

```bash
camera-tool capture frame.jpg
camera-tool count
camera-tool identify
camera-tool describe "How many people are in the living room?"
# choose a specific camera device
camera-tool capture frame.jpg --device 1
```

### Streamlit app

```bash
streamlit run -m camera_tool.streamlit_app
# or
camera-tool-app
# in the sidebar, pick the correct "Camera device index" (try 0 or 1)
```
