# <p align="center">🗺️ Intelligent Route Planner — DSA Visualizer</p>

<p align="center">
  <img src="assets/banner.png" alt="Intelligent Route Planner Banner" width="100%" style="border-radius: 14px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-00f2fe.svg?style=for-the-badge&logo=opensourceinitiative&logoColor=white" alt="License MIT" /></a>
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Leaflet-199900?style=for-the-badge&logo=leaflet&logoColor=white" alt="Leaflet.js" />
  <img src="https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly" />
</p>

---

## 🚀 Overview

The **Intelligent Route Planner** is a premium, high-fidelity portfolio application demonstrating core **Data Structures and Algorithms (DSA)** on graphs. Built using a sleek glassmorphic dark theme, it visualizes search and traversal algorithms—specifically **Breadth-First Search (BFS)**, **Depth-First Search (DFS)**, and **Dijkstra's Algorithm**—on a simulated city road network with dynamic traffic factors.

This project bridges theoretical computer science and real-world software engineering by mapping abstract nodes to geographic coordinates within actual cities (New Delhi, Mumbai, London, and San Francisco) and serving an interactive map interface using Leaflet.js inside a Streamlit web dashboard.

---

## 🌟 Key Features

*   **📍 Multi-Algorithm Navigation Visualizer**: Compare **Dijkstra's Algorithm** (for distance, speed-limit time, or traffic-optimized cost), **BFS** (min-hop routing), and **DFS** (deep-path backtracking).
*   **🌐 Real-World City Coordinate Mapping**: Nodes are mapped and linearly projected onto real-world coordinates for **New Delhi**, **Mumbai**, **London**, and **San Francisco** with active bounding boxes.
*   **🎨 Dynamic Map Style Themes**: Swap on-the-fly between *Google Maps Light*, *Google Maps Dark*, *Satellite Imagery*, and *Standard Streets* styles.
*   **🚥 Real-Time Traffic & Weight Multipliers**: Route edges are color-coded dynamically based on traffic intensity (Green for clear, Yellow for moderate, and Red for heavy delays).
*   **🔍 Interactive Step-by-Step Algorithm Tracer**: A sliding-step tracer allows developers to inspect the frontier list, Priority Queue (Min-Heap), BFS Queue, or DFS Stack at each visual stage of the path exploration.
*   **📊 Performance Benchmarking Dashboard**: Execute all algorithms concurrently to analyze path lengths, travel times, blended traffic costs, total node exploration counts, and search overhead step counts using interactive Plotly charts.

---

## 🧠 Dynamic Weight Metrics & Algorithms

The system computes weights dynamically based on routing strategies:

### 1. Distance Metric (Shortest Path)
Calculates physical road length in kilometers:
$$W(u, v) = \text{distance}$$

### 2. Time Metric (Fastest Path)
Calculates travel duration factoring in speed limits and traffic congestion:
$$\text{Effective Speed} = \frac{\text{Speed Limit}}{\text{Traffic Factor}}$$
$$W(u, v) = \frac{\text{Distance}}{\text{Effective Speed}}$$

### 3. Cost Metric (Traffic-Optimized Blended Path)
Weights roads to actively avoid heavy traffic bottlenecks:
$$W(u, v) = \text{Distance} \times (1.0 + (\text{Traffic Factor} - 1.0) \times 1.5)$$

---

## 📂 Project Structure

```bash
├── .gitignore
├── app.py                # Streamlit UI dashboard and Leaflet/HTML embedding
├── LICENSE               # MIT License file
├── requirements.txt      # Project requirements
├── data/
│   └── city_map.json     # Nodes (landmarks) and edges (roads) topology database
└── src/
    ├── __init__.py
    ├── algorithms.py     # BFS, DFS, and Dijkstra algorithm implementations
    ├── graph.py          # Adjacency List representation & weight calculators
    └── test_routing.py   # Test suite for path routing validation
```

---

## ⚙️ Installation & Running Locally

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/intelligent-route-planner.git
cd intelligent-route-planner
```

### 2. Install Dependencies
Ensure you have Python 3.8+ installed, then run:
```bash
pip install -r requirements.txt
```

### 3. Run the Streamlit Dashboard
```bash
streamlit run app.py
```
Open your browser and navigate to `http://localhost:8501` to view the interactive console.

---

## 🧪 Verification & Testing

To verify algorithm correctness and ensure all paths compute correctly, execute the automated test suite:

```bash
python -m src.test_routing
```

All 5 core routing tests (BFS, DFS, Dijkstra-Distance, Dijkstra-Time, and Dijkstra-Cost) must pass with output confirmation:
```text
=== Intelligent Route Planner Test Runner ===
Loading graph from: data/city_map.json
Graph loaded successfully.
Total nodes: 10
Total connections: 18

Testing BFS (Central Station 'A' -> Airport 'E'):
...
=== All Tests Passed Successfully ===
```

---

## 📄 License

This project is licensed under the terms of the MIT License.

Copyright (c) 2026 **Kamuju Sai Surya Venkat**

See the full text in the [LICENSE](LICENSE) file.
