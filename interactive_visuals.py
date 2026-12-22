
import networkx as nx

from pyvis.network import Network
from pathlib import Path
import webbrowser


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

GRAPH_FILE = (
    PROJECT_DIR
    / "data"
    / "schemes"
    / "agriculture_knowledge_graph.graphml"
)

OUTPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "schemes"
    / "interactive_knowledge_graph.html"
)


# ============================================================
# 2. NODE COLORS
# ============================================================

NODE_COLORS = {
    "Department": "#F4A261",
    "Scheme": "#4C78A8",
    "Beneficiary": "#59A14F",
    "Benefit": "#E15759"
}


# ============================================================
# 3. LOAD KNOWLEDGE GRAPH
# ============================================================

def load_graph():

    if not GRAPH_FILE.exists():

        raise FileNotFoundError(
            f"GraphML file not found: {GRAPH_FILE}"
        )

    print("Loading Knowledge Graph...")

    graph = nx.read_graphml(GRAPH_FILE)

    print(f"Nodes loaded: {graph.number_of_nodes()}")
    print(f"Edges loaded: {graph.number_of_edges()}")

    return graph


# ============================================================
# 4. CONFIGURE PYVIS NETWORK
# ============================================================

def create_network():

    net = Network(
        height="900px",
        width="100%",
        directed=True,
        bgcolor="#FFFFFF",
        font_color="#222222",
        notebook=False,
        cdn_resources="in_line"
    )

    # Force-directed layout
    net.set_options("""
    {
      "layout": {
        "improvedLayout": true
      },
      "physics": {
        "enabled": true,
        "solver": "forceAtlas2Based",
        "forceAtlas2Based": {
          "gravitationalConstant": -100,
          "centralGravity": 0.015,
          "springLength": 180,
          "springConstant": 0.08,
          "damping": 0.4,
          "avoidOverlap": 1
        },
        "minVelocity": 0.75,
        "stabilization": {
          "enabled": true,
          "iterations": 1000,
          "updateInterval": 100
        }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 150,
        "navigationButtons": true,
        "keyboard": {
          "enabled": true
        },
        "multiselect": true,
        "dragNodes": true,
        "zoomView": true
      },
      "nodes": {
        "shape": "dot",
        "borderWidth": 1,
        "shadow": true
      },
      "edges": {
        "arrows": {
          "to": {
            "enabled": true,
            "scaleFactor": 0.5
          }
        },
        "smooth": {
          "enabled": true,
          "type": "dynamic"
        },
        "width": 1,
        "color": {
          "inherit": false,
          "opacity": 0.55
        },
        "font": {
          "size": 10,
          "align": "middle"
        }
      }
    }
    """)

    return net


# ============================================================
# 5. ADD GRAPH NODES
# ============================================================

def add_nodes(net, graph):

    sizes = {
        "Department": 35,
        "Scheme": 16,
        "Beneficiary": 25,
        "Benefit": 25
    }

    for node_id, attributes in graph.nodes(data=True):

        node_type = attributes.get(
            "node_type",
            "Unknown"
        )

        name = attributes.get(
            "name",
            node_id
        )

        color = NODE_COLORS.get(
            node_type,
            "#AAAAAA"
        )

        # Tooltip information
        tooltip = (
            f"<b>{name}</b><br>"
            f"Type: {node_type}"
        )

        if attributes.get("scheme_id"):

            tooltip += (
                f"<br>Scheme ID: "
                f"{attributes['scheme_id']}"
            )

        if attributes.get("description"):

            tooltip += (
                f"<br><br>Description: "
                f"{attributes['description']}"
            )

        if attributes.get("source_url"):

            tooltip += (
                f"<br><br>Source URL: "
                f"{attributes['source_url']}"
            )

        # Shorten long scheme names for display
        display_label = name

        if node_type == "Scheme" and len(name) > 38:

            display_label = name[:35] + "..."

        net.add_node(
            node_id,
            label=display_label,
            title=tooltip,
            color=color,
            size=sizes.get(node_type, 18),
            group=node_type,
            font={
                "size": (
                    13 if node_type != "Scheme" else 10
                ),
                "face": "Arial",
                "color": "#222222"
            }
        )


# ============================================================
# 6. ADD GRAPH RELATIONSHIPS
# ============================================================

def add_edges(net, graph):

    relationship_colors = {
        "OFFERS": "#E69F00",
        "TARGETS": "#2E86C1",
        "PROVIDES": "#C44E52"
    }

    for source, target, attributes in graph.edges(data=True):

        relationship = attributes.get(
            "relationship",
            "RELATED_TO"
        )

        net.add_edge(
            source,
            target,
            title=relationship,
            arrows="to",
            color=relationship_colors.get(
                relationship,
                "#999999"
            ),
            width=1.5
        )


# ============================================================
# 7. GENERATE INTERACTIVE GRAPH
# ============================================================

def generate_graph(graph):

    print("\nPreparing interactive network...")

    # Create PyVis network
    net = create_network()

    # Add nodes
    add_nodes(net, graph)

    # Add relationships
    add_edges(net, graph)

    # Ensure output directory exists
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate HTML content
    html_content = net.generate_html(
        notebook=False
    )

    # Save HTML explicitly using UTF-8 encoding
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(html_content)

    print("\nInteractive Knowledge Graph generated successfully!")

    print(f"Nodes: {graph.number_of_nodes()}")
    print(f"Edges: {graph.number_of_edges()}")

    print(f"Output: {OUTPUT_FILE}")

    # Open HTML in default browser
    webbrowser.open(
        OUTPUT_FILE.resolve().as_uri()
    )


# ============================================================
# 8. MAIN EXECUTION
# ============================================================

def main():

    graph = load_graph()

    generate_graph(graph)


if __name__ == "__main__":

    main()
