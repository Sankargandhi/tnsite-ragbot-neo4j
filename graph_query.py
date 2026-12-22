
import networkx as nx
from pathlib import Path


# ==================================================
# 1. CONFIGURATION
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent

GRAPH_FILE = (
    PROJECT_DIR
    / "data"
    / "schemes"
    / "agriculture_knowledge_graph.graphml"
)


# ==================================================
# 2. LOAD KNOWLEDGE GRAPH
# ==================================================

def load_graph():

    if not GRAPH_FILE.exists():
        raise FileNotFoundError(
            f"Knowledge Graph file not found: {GRAPH_FILE}"
        )

    print("\nLoading Knowledge Graph...")

    graph = nx.read_graphml(GRAPH_FILE)

    print(f"Nodes loaded : {graph.number_of_nodes()}")
    print(f"Edges loaded : {graph.number_of_edges()}")

    return graph


# ==================================================
# 3. DISPLAY GRAPH SUMMARY
# ==================================================

def show_graph_summary(graph):

    print("\n" + "=" * 60)
    print("KNOWLEDGE GRAPH DATA SUMMARY")
    print("=" * 60)

    node_types = [
        "Department",
        "Scheme",
        "Beneficiary",
        "Benefit"
    ]

    for node_type in node_types:

        print(f"\n{node_type} Nodes")
        print("-" * 50)

        matching_nodes = []

        for node_id, attributes in graph.nodes(data=True):

            if attributes.get("node_type") == node_type:

                name = attributes.get("name", node_id)
                matching_nodes.append(name)

        if matching_nodes:

            for name in sorted(set(matching_nodes)):
                print(f"- {name}")

            print(f"Total {node_type} nodes: {len(matching_nodes)}")

        else:

            print(f"No {node_type} nodes found.")

    print("\n" + "=" * 60)


# ==================================================
# 4. HELPER FUNCTION: FIND CONNECTED NODES
# ==================================================

def get_connected_nodes(graph, node_id, relationship):

    connected_nodes = []

    for source, target, attributes in graph.edges(data=True):

        edge_relationship = attributes.get("relationship")

        if edge_relationship != relationship:
            continue

        if source == node_id:
            connected_nodes.append(target)

        elif target == node_id:
            connected_nodes.append(source)

    return connected_nodes


# ==================================================
# 5. SEARCH SCHEME BY NAME OR ID
# ==================================================

def search_scheme(graph, search_text):

    search_text = search_text.lower().strip()

    results = []

    for node_id, attributes in graph.nodes(data=True):

        if attributes.get("node_type") != "Scheme":
            continue

        scheme_name = attributes.get("name", "")
        scheme_id = str(attributes.get("scheme_id", ""))

        if (
            search_text in scheme_name.lower()
            or search_text == scheme_id
        ):

            results.append((node_id, attributes))

    print("\nSCHEME SEARCH RESULTS")
    print("-" * 60)

    if not results:

        print("No matching schemes found.")
        return

    for node_id, attributes in results:

        print(f"Scheme Name : {attributes.get('name')}")
        print(f"Scheme ID   : {attributes.get('scheme_id')}")
        print(f"Node ID     : {node_id}")
        print("-" * 60)


# ==================================================
# 6. FIND SCHEMES BY DEPARTMENT
# ==================================================

def find_schemes_by_department(graph, department_name):

    department_name = department_name.lower().strip()

    department_nodes = []

    for node_id, attributes in graph.nodes(data=True):

        if attributes.get("node_type") != "Department":
            continue

        name = attributes.get("name", "")

        if department_name in name.lower():

            department_nodes.append(node_id)

    print("\nSCHEMES BY DEPARTMENT")
    print("-" * 60)

    if not department_nodes:

        print("No matching department found.")
        return

    for department_id in department_nodes:

        department = graph.nodes[department_id].get("name")

        print(f"Department: {department}")

        scheme_nodes = get_connected_nodes(
            graph,
            department_id,
            "OFFERS"
        )

        if not scheme_nodes:
            print("No connected schemes found.")

        for scheme_id in scheme_nodes:

            scheme = graph.nodes[scheme_id]

            print(f"  - {scheme.get('name')}")

        print("-" * 60)


# ==================================================
# 7. FIND SCHEMES BY BENEFICIARY
# ==================================================

def find_schemes_by_beneficiary(graph, beneficiary_name):

    beneficiary_name = beneficiary_name.lower().strip()

    matching_beneficiaries = []

    for node_id, attributes in graph.nodes(data=True):

        if attributes.get("node_type") != "Beneficiary":
            continue

        name = attributes.get("name", "")

        if beneficiary_name in name.lower():

            matching_beneficiaries.append(node_id)

    print("\nSCHEMES BY BENEFICIARY")
    print("-" * 60)

    if not matching_beneficiaries:

        print("No matching beneficiary found.")

        print(
            "Tip: Select the graph summary option "
            "to see available beneficiary values."
        )

        return

    for beneficiary_id in matching_beneficiaries:

        beneficiary = graph.nodes[beneficiary_id].get("name")

        print(f"Beneficiary: {beneficiary}")

        scheme_nodes = get_connected_nodes(
            graph,
            beneficiary_id,
            "TARGETS"
        )

        if not scheme_nodes:
            print("No connected schemes found.")

        for scheme_id in scheme_nodes:

            scheme = graph.nodes[scheme_id]

            print(f"  - {scheme.get('name')}")

        print("-" * 60)


# ==================================================
# 8. FIND SCHEMES BY BENEFIT
# ==================================================

def find_schemes_by_benefit(graph, benefit_name):

    benefit_name = benefit_name.lower().strip()

    matching_benefits = []

    for node_id, attributes in graph.nodes(data=True):

        if attributes.get("node_type") != "Benefit":
            continue

        name = attributes.get("name", "")

        if benefit_name in name.lower():

            matching_benefits.append(node_id)

    print("\nSCHEMES BY BENEFIT")
    print("-" * 60)

    if not matching_benefits:

        print("No matching benefit found.")

        print(
            "Tip: Select the graph summary option "
            "to see available benefit values."
        )

        return

    for benefit_id in matching_benefits:

        benefit = graph.nodes[benefit_id].get("name")

        print(f"Benefit: {benefit}")

        scheme_nodes = get_connected_nodes(
            graph,
            benefit_id,
            "PROVIDES"
        )

        if not scheme_nodes:
            print("No connected schemes found.")

        for scheme_id in scheme_nodes:

            scheme = graph.nodes[scheme_id]

            print(f"  - {scheme.get('name')}")

        print("-" * 60)


# ==================================================
# 9. EXPLORE SCHEME RELATIONSHIPS
# ==================================================

def explore_scheme(graph, search_text):

    search_text = search_text.lower().strip()

    matching_schemes = []

    for node_id, attributes in graph.nodes(data=True):

        if attributes.get("node_type") != "Scheme":
            continue

        scheme_name = attributes.get("name", "").lower()
        scheme_id = str(attributes.get("scheme_id", ""))

        if (
            search_text in scheme_name
            or search_text == scheme_id
        ):

            matching_schemes.append((node_id, attributes))

    print("\nSCHEME RELATIONSHIP EXPLORATION")
    print("=" * 60)

    if not matching_schemes:

        print("Scheme not found.")
        return

    if len(matching_schemes) > 1:

        print("Multiple matching schemes found.")
        print("Please use the complete scheme name or scheme ID.")

        for node_id, attributes in matching_schemes:

            print(
                f"- {attributes.get('name')} "
                f"(ID: {attributes.get('scheme_id')})"
            )

        return

    node_id, scheme = matching_schemes[0]

    print(f"Scheme Name : {scheme.get('name')}")
    print(f"Scheme ID   : {scheme.get('scheme_id')}")

    print(
        f"Description : "
        f"{scheme.get('description', 'Not available')}"
    )

    print(
        f"Source URL  : "
        f"{scheme.get('source_url', 'Not available')}"
    )

    # Department relationship:
    # Department -> Scheme (OFFERS)

    print("\nCONNECTED DEPARTMENT")

    department_nodes = []

    for source, target, attributes in graph.edges(data=True):

        if (
            target == node_id
            and attributes.get("relationship") == "OFFERS"
        ):

            department_nodes.append(source)

    if department_nodes:

        for department_id in department_nodes:

            print(
                f"- {graph.nodes[department_id].get('name')}"
            )

    else:

        print("No department relationship found.")

    # Beneficiary relationship:
    # Scheme -> Beneficiary (TARGETS)

    print("\nTARGET BENEFICIARIES")

    beneficiary_nodes = get_connected_nodes(
        graph,
        node_id,
        "TARGETS"
    )

    if beneficiary_nodes:

        for beneficiary_id in beneficiary_nodes:

            print(
                f"- {graph.nodes[beneficiary_id].get('name')}"
            )

    else:

        print("No beneficiary relationships found.")

    # Benefit relationship:
    # Scheme -> Benefit (PROVIDES)

    print("\nBENEFITS PROVIDED")

    benefit_nodes = get_connected_nodes(
        graph,
        node_id,
        "PROVIDES"
    )

    if benefit_nodes:

        for benefit_id in benefit_nodes:

            print(
                f"- {graph.nodes[benefit_id].get('name')}"
            )

    else:

        print("No benefit relationships found.")

    print("\n" + "=" * 60)


# ==================================================
# 10. INTERACTIVE QUERY MENU
# ==================================================

def main():

    graph = load_graph()

    while True:

        print("\n")
        print("=" * 50)
        print("TAMIL NADU KNOWLEDGE GRAPH - QUERY ENGINE")
        print("=" * 50)

        print("1. Search Scheme by Name or ID")
        print("2. Find Schemes by Department")
        print("3. Find Schemes by Beneficiary")
        print("4. Find Schemes by Benefit")
        print("5. Explore Scheme Relationships")
        print("6. Show Available Graph Entities")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            value = input("Enter scheme name or ID: ")
            search_scheme(graph, value)

        elif choice == "2":

            value = input("Enter department name: ")
            find_schemes_by_department(graph, value)

        elif choice == "3":

            value = input("Enter beneficiary name: ")
            find_schemes_by_beneficiary(graph, value)

        elif choice == "4":

            value = input("Enter benefit name: ")
            find_schemes_by_benefit(graph, value)

        elif choice == "5":

            value = input("Enter scheme name or ID: ")
            explore_scheme(graph, value)

        elif choice == "6":

            show_graph_summary(graph)

        elif choice == "0":

            print("\nExiting Knowledge Graph Query Engine.")
            break

        else:

            print("\nInvalid choice. Please try again.")


# ==================================================
# 11. APPLICATION ENTRY POINT
# ==================================================

if __name__ == "__main__":

    main()
