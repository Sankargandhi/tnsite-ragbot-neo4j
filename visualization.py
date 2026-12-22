import networkx as nx
import matplotlib.pyplot as plt

from pathlib import Path
from collections import defaultdict
from matplotlib.patches import Patch
import textwrap


# ============================================================
# 1. FILE CONFIGURATION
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
    / "knowledge_graph_visualization.png"
)


# ============================================================
# 2. LOAD EXISTING KNOWLEDGE GRAPH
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
# 3. GROUP NODES BY TYPE
# ============================================================

def group_nodes(graph):

    nodes_by_type = defaultdict(list)

    for node, attributes in graph.nodes(data=True):

        node_type = attributes.get(
            "node_type",
            "Unknown"
        )

        nodes_by_type[node_type].append(node)

    return nodes_by_type


# ============================================================
# 4. CREATE LAYERED GRAPH POSITIONS
# ============================================================

def create_positions(nodes_by_type):

    positions = {}

    department_nodes = sorted(
        nodes_by_type.get("Department", [])
    )

    scheme_nodes = sorted(
        nodes_by_type.get("Scheme", [])
    )

    beneficiary_nodes = sorted(
        nodes_by_type.get("Beneficiary", [])
    )

    benefit_nodes = sorted(
        nodes_by_type.get("Benefit", [])
    )

    # Calculate graph height based on scheme count
    graph_height = max(14, len(scheme_nodes) * 0.38)

    # Department column
    for node in department_nodes:

        positions[node] = (0, graph_height / 2)

    # Scheme column
    scheme_spacing = (
        graph_height / max(len(scheme_nodes) - 1, 1)
    )

    for index, node in enumerate(scheme_nodes):

        y_position = (
            graph_height - index * scheme_spacing
        )

        positions[node] = (3, y_position)

    # Beneficiary column
    for index, node in enumerate(beneficiary_nodes):

        y_position = (
            graph_height / 2
            if len(beneficiary_nodes) == 1
            else graph_height - (
                index * graph_height /
                (len(beneficiary_nodes) - 1)
            )
        )

        positions[node] = (6, y_position)

    # Benefit column
    for index, node in enumerate(benefit_nodes):

        y_position = (
            graph_height / 2
            if len(benefit_nodes) == 1
            else graph_height - (
                index * graph_height /
                (len(benefit_nodes) - 1)
            )
        )

        positions[node] = (9, y_position)

    return positions, graph_height


# ============================================================
# 5. DRAW KNOWLEDGE GRAPH
# ============================================================

def visualize_graph(graph):

    nodes_by_type = group_nodes(graph)

    positions, graph_height = create_positions(
        nodes_by_type
    )

    # Colors for each node type
    node_colors = {
        "Department": "#F4A261",
        "Scheme": "#4C78A8",
        "Beneficiary": "#59A14F",
        "Benefit": "#E15759"
    }

    node_sizes = {
        "Department": 2200,
        "Scheme": 500,
        "Beneficiary": 1300,
        "Benefit": 1300
    }

    # Create figure
    fig, ax = plt.subplots(
        figsize=(23, max(16, graph_height * 0.55))
    )

    # --------------------------------------------------------
    # Draw edges
    # --------------------------------------------------------

    nx.draw_networkx_edges(
        graph,
        positions,
        ax=ax,
        edge_color="gray",
        width=0.8,
        alpha=0.25,
        arrows=True,
        arrowsize=8,
        connectionstyle="arc3,rad=0.03"
    )

    # --------------------------------------------------------
    # Draw nodes by type
    # --------------------------------------------------------

    for node_type, node_list in nodes_by_type.items():

        color = node_colors.get(
            node_type,
            "gray"
        )

        size = node_sizes.get(
            node_type,
            500
        )

        nx.draw_networkx_nodes(
            graph,
            positions,
            nodelist=node_list,
            node_color=color,
            node_size=size,
            edgecolors="black",
            linewidths=0.5,
            ax=ax
        )

    # --------------------------------------------------------
    # Draw labels
    # --------------------------------------------------------

    for node_type, node_list in nodes_by_type.items():

        labels = {}

        for node in node_list:

            attributes = graph.nodes[node]

            label = attributes.get(
                "name",
                node
            )

            if node_type == "Scheme":

                label = textwrap.shorten(
                    str(label),
                    width=45,
                    placeholder="..."
                )

            labels[node] = label

        font_size = (
            6 if node_type == "Scheme" else 8
        )

        nx.draw_networkx_labels(
            graph,
            positions,
            labels=labels,
            font_size=font_size,
            font_weight="normal",
            horizontalalignment="center",
            ax=ax
        )

    # --------------------------------------------------------
    # Add relationship labels
    # --------------------------------------------------------

    edge_labels = nx.get_edge_attributes(
        graph,
        "relationship"
    )

    nx.draw_networkx_edge_labels(
        graph,
        positions,
        edge_labels=edge_labels,
        font_size=6,
        font_color="darkred",
        rotate=False,
        ax=ax
    )

    # --------------------------------------------------------
    # Add legend
    # --------------------------------------------------------

    legend_items = [
        Patch(
            facecolor=color,
            edgecolor="black",
            label=node_type
        )
        for node_type, color in node_colors.items()
    ]

    ax.legend(
        handles=legend_items,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=4,
        fontsize=10
    )

    # --------------------------------------------------------
    # Add title
    # --------------------------------------------------------

    ax.set_title(
        "Tamil Nadu Government Schemes - Knowledge Graph",
        fontsize=18,
        fontweight="bold",
        pad=35
    )

    ax.axis("off")

    plt.tight_layout()

    # Save image
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    plt.savefig(
        OUTPUT_FILE,
        dpi=200,
        bbox_inches="tight"
    )

    print("\nVisualization generated successfully!")

    print(f"Output file: {OUTPUT_FILE}")

    plt.show()


# ============================================================
# 6. MAIN
# ============================================================

def main():

    graph = load_graph()

    visualize_graph(graph)


if __name__ == "__main__":
    main()