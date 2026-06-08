import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import json
import os
import time
from typing import Dict, List, Tuple, Any, Optional

# Set up page configurations
st.set_page_config(
    page_title="Intelligent Route Planner - DSA Visualizer",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Geographic data mapping for real-world city visualization
CITIES = {
    "New Delhi (Central)": {
        "lat_range": (28.6139, 28.6389),
        "lon_range": (77.2000, 77.2300),
        "desc": "Central Delhi around Connaught Place"
    },
    "Mumbai (South)": {
        "lat_range": (18.9200, 18.9800),
        "lon_range": (72.8100, 72.8600),
        "desc": "South Mumbai from Colaba to Mumbai Central"
    },
    "London (Central)": {
        "lat_range": (51.4850, 51.5250),
        "lon_range": (-0.1600, -0.0700),
        "desc": "Central London from Hyde Park to City of London"
    },
    "San Francisco (Downtown)": {
        "lat_range": (37.7550, 37.8050),
        "lon_range": (-122.4500, -122.3900),
        "desc": "Downtown San Francisco area"
    }
}

# Leaflet Basemap Options
MAP_STYLES = {
    "Google Maps Light": {
        "tile_url": "https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",
        "attribution": "&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> contributors &copy; <a href='https://carto.com/attributions'>CARTO</a>",
        "tooltip_color": "#202124",
        "text_shadow": "0 0 3px #ffffff, 0 0 3px #ffffff",
        "card_class": "gmaps-card",
        "mode_class": "gmaps-mode-selector",
        "active_class": "active"
    },
    "Google Maps Dark": {
        "tile_url": "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",
        "attribution": "&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> contributors &copy; <a href='https://carto.com/attributions'>CARTO</a>",
        "tooltip_color": "#f8fafc",
        "text_shadow": "0 0 3px #0f172a, 0 0 3px #0f172a",
        "card_class": "gmaps-card-dark",
        "mode_class": "gmaps-mode-selector-dark",
        "active_class": "active"
    },
    "Satellite Imagery": {
        "tile_url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        "attribution": "Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community",
        "tooltip_color": "#f8fafc",
        "text_shadow": "0 0 4px #000000, 0 0 4px #000000",
        "card_class": "gmaps-card-dark",
        "mode_class": "gmaps-mode-selector-dark",
        "active_class": "active"
    },
    "Standard Streets": {
        "tile_url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        "attribution": "&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a> contributors",
        "tooltip_color": "#0f172a",
        "text_shadow": "0 0 3px #ffffff, 0 0 3px #ffffff",
        "card_class": "gmaps-card",
        "mode_class": "gmaps-mode-selector",
        "active_class": "active"
    }
}

def project_coordinates(x: float, y: float, lat_range: Tuple[float, float], lon_range: Tuple[float, float]) -> Tuple[float, float]:
    """Linearly projects simulated node coordinates into a real city's Lat/Lon bounding box."""
    norm_x = (x - 1.0) / 9.0
    norm_y = (y - 1.0) / 9.0
    norm_x = max(0.0, min(1.0, norm_x))
    norm_y = max(0.0, min(1.0, norm_y))
    
    lat = lat_range[0] + norm_y * (lat_range[1] - lat_range[0])
    lon = lon_range[0] + norm_x * (lon_range[1] - lon_range[0])
    return lat, lon

def render_leaflet_map(
    g: Graph, 
    path: List[str], 
    step_idx: int, 
    steps: List[Dict[str, Any]], 
    start_node: str, 
    end_node: str, 
    city_name: str, 
    map_style_name: str
) -> str:
    """Generates the interactive Google Maps style HTML layer using Leaflet."""
    city_cfg = CITIES[city_name]
    lat_range = city_cfg["lat_range"]
    lon_range = city_cfg["lon_range"]
    
    style_cfg = MAP_STYLES[map_style_name]
    tile_url = style_cfg["tile_url"]
    attribution = style_cfg["attribution"]
    tooltip_color = style_cfg["tooltip_color"]
    text_shadow = style_cfg["text_shadow"]
    card_class = style_cfg["card_class"]
    mode_class = style_cfg["mode_class"]
    active_class = style_cfg["active_class"]
    
    # Project coordinates
    node_coords = {}
    for nid, details in g.nodes.items():
        lat, lon = project_coordinates(details["x"], details["y"], lat_range, lon_range)
        node_coords[nid] = [lat, lon]
        
    # Build node details list
    node_details = {}
    for nid, details in g.nodes.items():
        node_details[nid] = {
            "name": details["name"],
            "description": details["description"]
        }
        
    # Build road network edges
    edges = []
    for u in g.adjacency_list:
        for v, road in g.adjacency_list[u]:
            if u < v:
                edges.append({
                    "u": u,
                    "v": v,
                    "name": road["road_name"],
                    "distance": road["distance"],
                    "speed": road["speed_limit"],
                    "traffic": road["traffic_factor"]
                })
                
    # Final optimized route path segments
    path_segments = []
    if path:
        for i in range(len(path) - 1):
            u, v = path[i], path[i+1]
            road = g.get_road_details(u, v)
            path_segments.append({
                "u": u,
                "v": v,
                "name": road["road_name"] if road else "Road Link",
                "distance": road["distance"] if road else 0.0,
                "speed": road["speed_limit"] if road else 0,
                "traffic": road["traffic_factor"] if road else 1.0
            })
            
    # Trace step visited connections
    step_visited_edges = []
    for i in range(step_idx + 1):
        if i < len(steps):
            step_data = steps[i]
            action = step_data.get("action")
            if action in ["visit_neighbor", "push_neighbor"]:
                step_visited_edges.append({
                    "u": step_data["current"],
                    "v": step_data["neighbor"]
                })
            elif action == "relax":
                step_visited_edges.append({
                    "u": step_data["current"],
                    "v": step_data["neighbor"]
                })
                
    step_data = steps[step_idx] if step_idx < len(steps) else {}
    current_node = step_data.get("current", "")
    
    # Visited order up to current step
    visited_nodes = []
    if "visited_order" in step_data:
        visited_nodes = list(step_data["visited_order"])
    elif "visited" in step_data:
        visited_nodes = list(step_data["visited"])
    else:
        for i in range(step_idx + 1):
            if i < len(steps):
                c = steps[i].get("current")
                if c and c not in visited_nodes:
                    visited_nodes.append(c)
                    
    # Frontier elements at current step
    frontier_nodes = []
    if "queue" in step_data:
        frontier_nodes = list(step_data["queue"])
    elif "stack" in step_data:
        frontier_nodes = list(step_data["stack"])
    elif "heap" in step_data:
        frontier_nodes = [item[1] for item in step_data["heap"]]
        
    is_final_step = "true" if step_idx == len(steps) - 1 else "false"
    
    html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        html, body, #map {
            width: 100%;
            height: 100%;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', -apple-system, sans-serif;
            background-color: #0e1117;
        }
        .leaflet-popup-content-wrapper {
            background: rgba(15, 23, 42, 0.95);
            color: #f8fafc;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(8px);
        }
        .leaflet-popup-tip {
            background: rgba(15, 23, 42, 0.95);
        }
        .leaflet-popup-content {
            margin: 12px;
            font-size: 13px;
            line-height: 1.5;
        }
        .gmaps-card {
            position: absolute;
            top: 15px;
            left: 15px;
            z-index: 1000;
            background: white;
            padding: 12px 16px;
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            width: 250px;
            color: #202124;
            border: 1px solid #dadce0;
        }
        .gmaps-card-dark {
            position: absolute;
            top: 15px;
            left: 15px;
            z-index: 1000;
            background: #1e293b;
            padding: 12px 16px;
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);
            width: 250px;
            color: #f8fafc;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .gmaps-card h4, .gmaps-card-dark h4 {
            margin: 0 0 6px 0;
            font-size: 14px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .gmaps-card p {
            margin: 3px 0;
            font-size: 12px;
            color: #5f6368;
        }
        .gmaps-card-dark p {
            margin: 3px 0;
            font-size: 12px;
            color: #94a3b8;
        }
        .gmaps-mode-selector {
            display: flex;
            gap: 12px;
            margin-top: 8px;
            border-top: 1px solid #e8eaed;
            padding-top: 8px;
            justify-content: space-around;
        }
        .gmaps-mode-selector-dark {
            display: flex;
            gap: 12px;
            margin-top: 8px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            padding-top: 8px;
            justify-content: space-around;
        }
        .gmaps-mode-icon {
            font-size: 16px;
            cursor: pointer;
            opacity: 0.5;
            transition: all 0.2s ease;
        }
        .gmaps-mode-icon.active {
            opacity: 1;
            transform: scale(1.15);
            color: #1a73e8;
        }
        .gmaps-mode-icon-dark.active {
            opacity: 1;
            transform: scale(1.15);
            color: #38bdf8;
        }
    </style>
</head>
<body>
    <div id="map"></div>
    <div class="{CARD_CLASS}">
        <h4>🗺️ Google Maps Navigation</h4>
        <p><strong>From:</strong> {START_NAME}</p>
        <p><strong>To:</strong> {END_NAME}</p>
        <div class="{MODE_CLASS}">
            <span class="gmaps-mode-icon {ACTIVE_CLASS}" title="Driving">🚗</span>
            <span class="gmaps-mode-icon" title="Transit">🚇</span>
            <span class="gmaps-mode-icon" title="Walking">🚶</span>
            <span class="gmaps-mode-icon" title="Cycling">🚲</span>
        </div>
    </div>
    <script>
        var map = L.map('map', {
            zoomControl: false,
            maxZoom: 18
        });
        
        L.control.zoom({ position: 'bottomright' }).addTo(map);
        
        var tiles = L.tileLayer('{TILE_URL}', {
            attribution: `{ATTRIBUTION}`,
            maxZoom: 18
        }).addTo(map);

        var nodeCoords = {NODE_COORDS_JSON};
        var nodeDetails = {NODE_DETAILS_JSON};
        var edges = {EDGES_JSON};
        var finalPathSegments = {PATH_SEGMENTS_JSON};
        var stepVisitedEdges = {STEP_VISITED_EDGES_JSON};
        var isFinalStep = {IS_FINAL_STEP};
        
        // Draw normal roads
        edges.forEach(function(edge) {
            var latlngs = [
                nodeCoords[edge.u],
                nodeCoords[edge.v]
            ];
            
            var color = '#64748b';
            var opacity = 0.25;
            var weight = 4;
            
            if (edge.traffic > 1.5) {
                color = '#ef4444';
                opacity = 0.4;
            } else if (edge.traffic > 1.2) {
                color = '#f59e0b';
                opacity = 0.4;
            } else {
                color = '#10b981';
                opacity = 0.4;
            }
            
            var polyline = L.polyline(latlngs, {
                color: color,
                weight: weight,
                opacity: opacity,
                dashArray: '2, 5'
            }).addTo(map);
            
            polyline.bindPopup("<b>" + edge.name + "</b><br>Distance: " + edge.distance + " km<br>Speed Limit: " + edge.speed + " km/h<br>Traffic Factor: " + edge.traffic + "x");
        });
        
        // Draw explored edges
        stepVisitedEdges.forEach(function(edge) {
            var latlngs = [
                nodeCoords[edge.u],
                nodeCoords[edge.v]
            ];
            L.polyline(latlngs, {
                color: '#00f2fe',
                weight: 4,
                opacity: 0.8,
                dashArray: '5, 5'
            }).addTo(map);
        });

        // Draw Google Maps route
        if (isFinalStep && finalPathSegments.length > 0) {
            // Underlay white border
            finalPathSegments.forEach(function(seg) {
                var latlngs = [
                    nodeCoords[seg.u],
                    nodeCoords[seg.v]
                ];
                L.polyline(latlngs, {
                    color: '#ffffff',
                    weight: 10,
                    opacity: 0.95
                }).addTo(map);
            });
            
            // Route line colored by traffic
            finalPathSegments.forEach(function(seg) {
                var latlngs = [
                    nodeCoords[seg.u],
                    nodeCoords[seg.v]
                ];
                
                var routeColor = '#1a73e8'; // Google Maps blue
                if (seg.traffic > 1.5) {
                    routeColor = '#ea4335'; // Heavy red
                } else if (seg.traffic > 1.2) {
                    routeColor = '#fbbc05'; // Moderate yellow
                } else {
                    routeColor = '#1a73e8'; // Clear blue
                }
                
                var poly = L.polyline(latlngs, {
                    color: routeColor,
                    weight: 6,
                    opacity: 0.95
                }).addTo(map);
                
                poly.bindPopup("<b>" + seg.name + " (Route)</b><br>Distance: " + seg.distance + " km<br>Speed: " + seg.speed + " km/h<br>Traffic Delay: " + seg.traffic + "x");
            });
        }
        
        var startNodeId = '{START_NODE_ID}';
        var endNodeId = '{END_NODE_ID}';
        var currentNodeId = '{CURRENT_NODE_ID}';
        var frontierNodes = {FRONTIER_NODES_JSON};
        var visitedNodes = {VISITED_NODES_JSON};
        
        var bounds = [];
        
        Object.keys(nodeCoords).forEach(function(nodeId) {
            var latlng = nodeCoords[nodeId];
            var name = nodeDetails[nodeId].name;
            var desc = nodeDetails[nodeId].description;
            bounds.push(latlng);
            
            var markerHtml = "";
            var iconSize = [30, 30];
            var iconAnchor = [15, 15];
            
            if (nodeId === startNodeId) {
                // Green pin
                markerHtml = `<div style="
                    background-color: #10b981; 
                    border: 3px solid #ffffff; 
                    border-radius: 50%; 
                    width: 24px; 
                    height: 24px; 
                    box-shadow: 0 2px 6px rgba(0,0,0,0.4);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                ">A</div>`;
            } else if (nodeId === endNodeId) {
                // Red pin
                markerHtml = `<div style="
                    position: relative;
                    width: 32px;
                    height: 32px;
                    margin-top: -16px;
                ">
                    <svg viewBox="0 0 24 24" width="32" height="32" style="filter: drop-shadow(0px 2px 4px rgba(0,0,0,0.45));">
                        <path fill="#ea4335" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
                    </svg>
                </div>`;
                iconSize = [32, 32];
                iconAnchor = [16, 16];
            } else if (nodeId === currentNodeId) {
                // Pulsing yellow
                markerHtml = `<div style="
                    position: relative;
                    width: 20px;
                    height: 20px;
                ">
                    <div style="
                        position: absolute;
                        background-color: rgba(251, 191, 36, 0.4);
                        border-radius: 50%;
                        width: 36px;
                        height: 36px;
                        top: -8px;
                        left: -8px;
                        animation: pulse 1.5s infinite ease-in-out;
                    "></div>
                    <div style="
                        background-color: #fbbf24; 
                        border: 2px solid #ffffff; 
                        border-radius: 50%; 
                        width: 16px; 
                        height: 16px; 
                        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                        position: relative;
                        z-index: 10;
                    "></div>
                </div>`;
            } else if (frontierNodes.includes(nodeId)) {
                // Orange
                markerHtml = `<div style="
                    background-color: #f97316; 
                    border: 2px solid #ffffff; 
                    border-radius: 50%; 
                    width: 14px; 
                    height: 14px; 
                    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                "></div>`;
                iconSize = [14, 14];
                iconAnchor = [7, 7];
            } else if (visitedNodes.includes(nodeId)) {
                // Cyan
                markerHtml = `<div style="
                    background-color: #06b6d4; 
                    border: 2px solid #ffffff; 
                    border-radius: 50%; 
                    width: 12px; 
                    height: 12px; 
                    box-shadow: 0 1px 3px rgba(0,0,0,0.3);
                "></div>`;
                iconSize = [12, 12];
                iconAnchor = [6, 6];
            } else {
                // Gray
                markerHtml = `<div style="
                    background-color: #64748b; 
                    border: 2px solid #ffffff; 
                    border-radius: 50%; 
                    width: 10px; 
                    height: 10px; 
                    box-shadow: 0 1px 2px rgba(0,0,0,0.2);
                "></div>`;
                iconSize = [10, 10];
                iconAnchor = [5, 5];
            }
            
            var customIcon = L.divIcon({
                html: markerHtml,
                className: '',
                iconSize: iconSize,
                iconAnchor: iconAnchor
            });
            
            var marker = L.marker(latlng, { icon: customIcon }).addTo(map);
            
            var labelOffset = (nodeId === endNodeId) ? [0, -4] : [0, 8];
            marker.bindTooltip(name, {
                permanent: true,
                direction: 'bottom',
                className: 'leaflet-tooltip-own',
                offset: labelOffset
            });
            
            marker.bindPopup("<b>" + name + "</b><br>" + desc);
        });
        
        var styleEl = document.createElement('style');
        styleEl.innerHTML = `
            @keyframes pulse { 
                0% { transform: scale(0.5); opacity: 1; } 
                100% { transform: scale(1.5); opacity: 0; } 
            }
            .leaflet-tooltip-own {
                background: transparent !important;
                border: none !important;
                box-shadow: none !important;
                color: {TOOLTIP_COLOR} !important;
                font-weight: 600 !important;
                font-size: 10px !important;
                text-shadow: {TEXT_SHADOW} !important;
                padding: 0 !important;
                white-space: nowrap !important;
            }
        `;
        document.head.appendChild(styleEl);
        
        map.fitBounds(bounds, { padding: [50, 50] });
    </script>
</body>
</html>
"""

    start_name = g.nodes[start_node]["name"]
    end_name = g.nodes[end_node]["name"]
    
    html = html_template.replace("{CARD_CLASS}", card_class) \
                         .replace("{START_NAME}", start_name) \
                         .replace("{END_NAME}", end_name) \
                         .replace("{MODE_CLASS}", mode_class) \
                         .replace("{ACTIVE_CLASS}", active_class) \
                         .replace("{TILE_URL}", tile_url) \
                         .replace("{ATTRIBUTION}", attribution) \
                         .replace("{NODE_COORDS_JSON}", json.dumps(node_coords)) \
                         .replace("{NODE_DETAILS_JSON}", json.dumps(node_details)) \
                         .replace("{EDGES_JSON}", json.dumps(edges)) \
                         .replace("{PATH_SEGMENTS_JSON}", json.dumps(path_segments)) \
                         .replace("{STEP_VISITED_EDGES_JSON}", json.dumps(step_visited_edges)) \
                         .replace("{IS_FINAL_STEP}", is_final_step) \
                         .replace("{START_NODE_ID}", start_node) \
                         .replace("{END_NODE_ID}", end_node) \
                         .replace("{CURRENT_NODE_ID}", current_node) \
                         .replace("{FRONTIER_NODES_JSON}", json.dumps(frontier_nodes)) \
                         .replace("{VISITED_NODES_JSON}", json.dumps(visited_nodes)) \
                         .replace("{TOOLTIP_COLOR}", tooltip_color) \
                         .replace("{TEXT_SHADOW}", text_shadow)
                         
    return html

# Injected premium glassmorphic dark-theme styles
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif !important;
        background: radial-gradient(circle at 50% 50%, #0f172a 0%, #020617 100%) !important;
        color: #f1f5f9 !important;
    }
    
    /* Header Typography styling */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
    }
    
    /* Sidebar Overrides */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.7) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    
    section[data-testid="stSidebar"] h3 {
        color: #f1f5f9 !important;
        background: none !important;
        -webkit-text-fill-color: initial !important;
        font-size: 1.25rem !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        padding-bottom: 8px;
        margin-bottom: 15px;
    }
    
    /* Custom styled metric containers */
    [data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.45) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 10px 12px !important;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        background: rgba(30, 41, 59, 0.6) !important;
        border-color: rgba(0, 242, 254, 0.3) !important;
        box-shadow: 0 12px 30px rgba(0, 242, 254, 0.1) !important;
    }
    
    [data-testid="stMetric"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        width: 4px;
        background: linear-gradient(to bottom, #00f2fe, #4facfe);
    }
    
    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.68rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.3px !important;
        margin-bottom: 4px !important;
        white-space: nowrap !important;
    }
    
    [data-testid="stMetricLabel"] > div {
        overflow: visible !important;
        text-overflow: unset !important;
        white-space: nowrap !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
        white-space: nowrap !important;
    }
    
    /* Tabs Custom styling */
    div[data-testid="stTabBar"] {
        background: rgba(15, 23, 42, 0.4) !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
        padding: 4px 10px !important;
        border-radius: 12px 12px 0 0 !important;
    }
    
    button[data-testid="stTabBarTab"] {
        color: #94a3b8 !important;
        font-weight: 500 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        padding: 8px 16px !important;
        border-radius: 8px !important;
        transition: all 0.2s ease;
    }
    
    button[data-testid="stTabBarTab"][aria-selected="true"] {
        color: #00f2fe !important;
        background: rgba(255, 255, 255, 0.05) !important;
        font-weight: 600 !important;
    }
    
    /* Custom Info panels styling */
    div.stAlert {
        background: rgba(30, 41, 59, 0.35) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
    }
    
    /* DataFrame styling */
    div[data-testid="stDataFrame"] {
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 14px !important;
        overflow: hidden !important;
        background: rgba(15, 23, 42, 0.3) !important;
    }
    
    /* Expander overrides */
    div[data-testid="stExpander"] {
        background: rgba(30, 41, 59, 0.25) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }
</style>
""", unsafe_allow_html=True)

# Import local modules
from src.graph import Graph
from src.algorithms import bfs, dfs, dijkstra

@st.cache_resource
def get_cached_graph(json_path: str) -> Graph:
    """Loads and caches the city map graph structure."""
    g = Graph()
    g.load_from_json(json_path)
    return g

# Path to city map JSON
DATA_PATH = os.path.join("data", "city_map.json")
if not os.path.exists(DATA_PATH):
    # Fallback to local workspace check
    DATA_PATH = "data/city_map.json"

graph = get_cached_graph(DATA_PATH)

def compute_path_metrics(g: Graph, path: List[str]) -> Dict[str, float]:
    """Helper to compute distance, travel time, and blended cost for a path."""
    if not path or len(path) < 2:
        return {"distance": 0.0, "time": 0.0, "cost": 0.0}
    
    dist = 0.0
    time_taken = 0.0
    cost = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i+1]
        dist += g.calculate_weight(u, v, "distance")
        time_taken += g.calculate_weight(u, v, "time")
        cost += g.calculate_weight(u, v, "cost")
    return {"distance": dist, "time": time_taken, "cost": cost}

# App Title
st.title("🗺️ Intelligent Route Planner")
st.markdown("An industry-oriented Graph Algorithm Visualizer demonstrating BFS, DFS, and Dijkstra's algorithm with traffic-aware routing.")

# Tabs
tab_planner, tab_compare = st.tabs([
    "📍 Route Planner & Visualizer", 
    "📊 Algorithm Comparison"
])

# Retrieve Node lists for selectboxes
node_options = {nid: f"{details['name']} ({nid})" for nid, details in graph.nodes.items()}
node_ids = list(graph.nodes.keys())

# Sidebar controls
with st.sidebar:
    st.markdown("### ⚙️ Navigation Settings")
    
    start_node = st.selectbox(
        "Start Location",
        options=node_ids,
        format_func=lambda nid: node_options[nid],
        index=0 # Central Station
    )
    
    end_node = st.selectbox(
        "Destination Location",
        options=node_ids,
        format_func=lambda nid: node_options[nid],
        index=4 # Airport
    )
    
    algorithm_choice = st.selectbox(
        "Routing Algorithm",
        options=["Dijkstra", "BFS (Breadth-First Search)", "DFS (Depth-First Search)"]
    )
    
    # Show metric option only for Dijkstra
    if "Dijkstra" in algorithm_choice:
        routing_metric = st.selectbox(
            "Routing Strategy / Metric",
            options=["Distance (Shortest Path)", "Time (Fastest Path)", "Cost (Traffic Optimized)"],
            index=0
        )
        metric_key = "distance" if "Distance" in routing_metric else ("time" if "Time" in routing_metric else "cost")
    else:
        metric_key = "distance"
        
    st.markdown("---")
    st.markdown("### 🗺️ Map Settings")
    
    selected_city = st.selectbox(
        "Virtual Bounding City",
        options=list(CITIES.keys()),
        index=0
    )
    
    selected_map_style = st.selectbox(
        "Map Styling Theme",
        options=list(MAP_STYLES.keys()),
        index=0
    )
    
    st.markdown("---")
    st.markdown("### 🚦 City Network Legend")
    st.markdown("""
    - **Distance**: Road physical length (km)
    - **Speed Limit**: Max legal speed (km/h)
    - **Traffic Factor**: Delay multiplier (1.0 = clear, 2.0 = heavy traffic)
    """)

# ----------------- TAB 1: Planner & Visualizer -----------------
with tab_planner:
    if start_node == end_node:
        st.warning("⚠️ Start and destination locations are the same! Please select different locations.")
    else:
        # Run algorithm
        if "Dijkstra" in algorithm_choice:
            result = dijkstra(graph, start_node, end_node, metric=metric_key)
            alg_name = f"Dijkstra's ({routing_metric.split(' ')[0]})"
        elif "BFS" in algorithm_choice:
            result = bfs(graph, start_node, end_node)
            alg_name = "BFS"
        else:
            result = dfs(graph, start_node, end_node)
            alg_name = "DFS"
            
        path = result["path"]
        cost = result["cost"]
        visited_order = result["visited_order"]
        steps = result["steps"]
        
        if not path:
            st.error(f"❌ No path could be found between {graph.nodes[start_node]['name']} and {graph.nodes[end_node]['name']}.")
        else:
            # Layout: Left for controls & map, Right for details & steps
            col_map, col_details = st.columns([7, 5])
            
            with col_details:
                st.markdown(f"### 🏁 Routing Results: {alg_name}")
                
                # Dynamic explanation based on the algorithm and criteria
                if "Dijkstra" in alg_name:
                    metric_desc = "shortest physical distance" if metric_key == "distance" else ("fastest travel time (considering speed limits and traffic delays)" if metric_key == "time" else "blended traffic cost to avoid congested areas")
                    st.info(f"🏆 **Path Optimization**: Dijkstra's algorithm computed this route for the **{metric_desc}** by dynamically weighting connections in a Min-Heap.")
                elif "BFS" in alg_name:
                    st.info("🏆 **Min-Hop Path**: BFS traversed the graph layer-by-layer to discover the path containing the **fewest road connections (hops)**, ignoring speed and traffic weights.")
                else:
                    st.warning("🧭 **Backtracked Path**: DFS explored deep paths without a cost priority. Note that DFS does **not** guarantee shortest or fastest navigation.")

                # Metrics cards row with smooth count-up animation
                metrics = compute_path_metrics(graph, path)
                target_dist = metrics['distance']
                target_time = metrics['time'] * 60
                target_cost = metrics['cost']
                
                m_col1, m_col2, m_col3 = st.columns(3)
                with m_col1:
                    metric_dist = st.empty()
                with m_col2:
                    metric_time = st.empty()
                with m_col3:
                    metric_cost = st.empty()
                
                # Run the step-wise counter animation
                steps_count = 12
                for step in range(steps_count + 1):
                    fraction = step / steps_count
                    curr_dist = target_dist * fraction
                    curr_time = target_time * fraction
                    curr_cost = target_cost * fraction
                    
                    metric_dist.metric(label="📏 Distance", value=f"{curr_dist:.2f} km")
                    metric_time.metric(label="⏱️ Travel Time", value=f"{curr_time:.1f} mins")
                    metric_cost.metric(label="⛽ Blended Cost", value=f"{curr_cost:.2f}")
                    time.sleep(0.015)
                
                st.markdown("### 🧭 Route Summary")
                route_str = " ➔ ".join([f"**{graph.nodes[node]['name']}**" for node in path])
                st.success(f"**Path**: {route_str}")
                
                # Expandable turn-by-turn navigation details
                with st.expander("🗺️ Turn-by-Turn Navigation Details", expanded=True):
                    for i in range(len(path)):
                        node = path[i]
                        node_name = graph.nodes[node]['name']
                        node_desc = graph.nodes[node].get('description', '')
                        
                        # Node point description
                        if i == 0:
                            st.markdown(f"🟢 **Start**: **{node_name}** (*{node_desc}*)")
                        elif i == len(path) - 1:
                            st.markdown(f"🏁 **Destination**: **{node_name}** (*{node_desc}*)")
                        else:
                            st.markdown(f"🔵 **Waypoint**: **{node_name}** (*{node_desc}*)")
                        
                        # Edge segment description if not last
                        if i < len(path) - 1:
                            u, v = path[i], path[i+1]
                            road = graph.get_road_details(u, v)
                            if road:
                                dist = road['distance']
                                speed = road['speed_limit']
                                traffic = road['traffic_factor']
                                
                                if traffic > 1.5:
                                    traffic_desc = "🔴 Heavy Traffic"
                                elif traffic > 1.2:
                                    traffic_desc = "🟡 Moderate Traffic"
                                else:
                                    traffic_desc = "🟢 Clear Road"
                                    
                                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;⏷ *via **{road['road_name']}** ({dist} km | {speed} km/h limit | {traffic_desc})*")
                
                st.markdown("---")
                st.markdown("### 🔍 Step-by-Step Algorithm Tracer")
                st.markdown("Step through how the algorithm traversed the graph to find this path:")
                
                # Step slider
                step_idx = st.slider("Step Tracker", 0, len(steps) - 1, len(steps) - 1)
                curr_step = steps[step_idx]
                
                # Display current step description
                st.info(f"**Step {step_idx + 1} of {len(steps)} ({curr_step.get('action', 'explore').upper()})**  \n{curr_step.get('message', '')}")
                
                # Data structures in current step
                if "queue" in curr_step:
                    q_names = [graph.nodes[n]['name'] for n in curr_step['queue']]
                    st.write(f"**BFS Queue (FIFO)**: {', '.join(q_names) if q_names else 'Empty'}")
                elif "stack" in curr_step:
                    s_names = [graph.nodes[n]['name'] for n in curr_step['stack']]
                    st.write(f"**DFS Stack (LIFO)**: {', '.join(s_names) if s_names else 'Empty'}")
                elif "heap" in curr_step:
                    # Heap contains tuples (cost, node)
                    h_names = [f"{graph.nodes[item[1]]['name']} ({item[0]:.2f})" for item in curr_step['heap']]
                    st.write(f"**Min-Heap (Priority Queue)**: {', '.join(h_names) if h_names else 'Empty'}")
            
            with col_map:
                st.markdown("### 🗺️ Live Navigation View")
                
                # Render Leaflet map
                map_html = render_leaflet_map(
                    g=graph,
                    path=path,
                    step_idx=step_idx,
                    steps=steps,
                    start_node=start_node,
                    end_node=end_node,
                    city_name=selected_city,
                    map_style_name=selected_map_style
                )
                
                # In Streamlit, components.html requires a height. We use 600px.
                components.html(map_html, height=600, scrolling=False)
                
                # Controls for trace walkthrough
                st.info("💡 **Interactive Map**: Drag to pan, scroll to zoom. Hover over nodes/roads to see attributes. The pulsing yellow node represents the current visual step search point.")

# ----------------- TAB 2: Comparison Dashboard -----------------
with tab_compare:
    st.markdown("### 📊 Multi-Algorithm Benchmark Study")
    st.markdown("Running algorithms simultaneously on the same Start and Destination locations to analyze path efficiency and search overhead.")
    
    if start_node == end_node:
        st.warning("⚠️ Start and destination locations are the same! Select different nodes to see a benchmark comparison.")
    else:
        # Run all three
        res_dijkstra_dist = dijkstra(graph, start_node, end_node, metric="distance")
        res_dijkstra_time = dijkstra(graph, start_node, end_node, metric="time")
        res_dijkstra_cost = dijkstra(graph, start_node, end_node, metric="cost")
        res_bfs = bfs(graph, start_node, end_node)
        res_dfs = dfs(graph, start_node, end_node)
        
        # Paths
        p_dijkstra_dist = res_dijkstra_dist["path"]
        p_dijkstra_time = res_dijkstra_time["path"]
        p_dijkstra_cost = res_dijkstra_cost["path"]
        p_bfs = res_bfs["path"]
        p_dfs = res_dfs["path"]
        
        # Compute metrics
        m_dijkstra_dist = compute_path_metrics(graph, p_dijkstra_dist)
        m_dijkstra_time = compute_path_metrics(graph, p_dijkstra_time)
        m_dijkstra_cost = compute_path_metrics(graph, p_dijkstra_cost)
        m_bfs = compute_path_metrics(graph, p_bfs)
        m_dfs = compute_path_metrics(graph, p_dfs)
        
        # Build comparison table
        comparison_data = {
            "Algorithm": [
                "Dijkstra (Shortest Dist)", 
                "Dijkstra (Fastest Time)", 
                "Dijkstra (Traffic Optimized)",
                "BFS (Minimum Edges)", 
                "DFS (Backtracking Path)"
            ],
            "Path Taken": [
                " ➔ ".join(p_dijkstra_dist),
                " ➔ ".join(p_dijkstra_time),
                " ➔ ".join(p_dijkstra_cost),
                " ➔ ".join(p_bfs),
                " ➔ ".join(p_dfs)
            ],
            "Total Distance (km)": [
                round(m_dijkstra_dist["distance"], 2),
                round(m_dijkstra_time["distance"], 2),
                round(m_dijkstra_cost["distance"], 2),
                round(m_bfs["distance"], 2),
                round(m_dfs["distance"], 2)
            ],
            "Total Travel Time (mins)": [
                round(m_dijkstra_dist["time"] * 60, 1),
                round(m_dijkstra_time["time"] * 60, 1),
                round(m_dijkstra_cost["time"] * 60, 1),
                round(m_bfs["time"] * 60, 1),
                round(m_dfs["time"] * 60, 1)
            ],
            "Blended Traffic Cost": [
                round(m_dijkstra_dist["cost"], 2),
                round(m_dijkstra_time["cost"], 2),
                round(m_dijkstra_cost["cost"], 2),
                round(m_bfs["cost"], 2),
                round(m_dfs["cost"], 2)
            ],
            "Nodes Explored (Visited)": [
                len(res_dijkstra_dist["visited_order"]),
                len(res_dijkstra_time["visited_order"]),
                len(res_dijkstra_cost["visited_order"]),
                len(res_bfs["visited_order"]),
                len(res_dfs["visited_order"])
            ],
            "Execution Steps Taken": [
                len(res_dijkstra_dist["steps"]),
                len(res_dijkstra_time["steps"]),
                len(res_dijkstra_cost["steps"]),
                len(res_bfs["steps"]),
                len(res_dfs["steps"])
            ]
        }
        
        df_compare = pd.DataFrame(comparison_data)
        st.dataframe(df_compare, hide_index=True, use_container_width=True)
        
        st.markdown("### 📊 Performance Charts")
        chart_col1, chart_col2 = st.columns(2)
        
        # Chart 1: Distance vs Travel Time
        with chart_col1:
            fig_bar1 = go.Figure()
            fig_bar1.add_trace(go.Bar(
                x=comparison_data["Algorithm"],
                y=comparison_data["Total Distance (km)"],
                name="Distance (km)",
                marker_color="#00f2fe"
            ))
            fig_bar1.add_trace(go.Bar(
                x=comparison_data["Algorithm"],
                y=comparison_data["Total Travel Time (mins)"],
                name="Travel Time (mins)",
                marker_color="#ff0055"
            ))
            fig_bar1.update_layout(
                title="Path Metric Efficiency Comparison",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f0f2f6'),
                barmode='group'
            )
            st.plotly_chart(fig_bar1, use_container_width=True)
            
        # Chart 2: Visited Nodes & Traversal Steps
        with chart_col2:
            fig_bar2 = go.Figure()
            fig_bar2.add_trace(go.Bar(
                x=comparison_data["Algorithm"],
                y=comparison_data["Nodes Explored (Visited)"],
                name="Nodes Visited",
                marker_color="#ffea00"
            ))
            fig_bar2.add_trace(go.Bar(
                x=comparison_data["Algorithm"],
                y=comparison_data["Execution Steps Taken"],
                name="Total Steps",
                marker_color="#ff9f00"
            ))
            fig_bar2.update_layout(
                title="Search Overhead Comparison",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f0f2f6'),
                barmode='group'
            )
            st.plotly_chart(fig_bar2, use_container_width=True)
            
        with st.expander("💡 Observations & Key Takeaways", expanded=True):
            st.markdown("""
            - **BFS (Breadth-First Search)** finds the route with the fewest number of road segments (edges) but ignores speed limits, traffic, and distance completely.
            - **DFS (Depth-First Search)** is a backtracking algorithm that wanders deep into the graph, often returning highly inefficient, non-optimal paths with high search overhead.
            - **Dijkstra (Shortest Dist)** guarantees the mathematically shortest route in physical distance.
            - **Dijkstra (Fastest Time)** selects highways and high speed limit routes to minimize travel time, even if the physical distance is longer.
            - **Dijkstra (Traffic Optimized)** dynamically avoids highly congested roads, optimizing for a balanced experience.
            """)


