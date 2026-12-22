
import sys
from pathlib import Path

import networkx as nx

from neo4j_connection import create_connection, NEO4J_DATABASE


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

GRAPHML_FILE = (
    PROJECT_DIR
    / "data"
    / "schemes"
    / "agriculture_knowledge_graph.graphml"
)

BATCH_SIZE = 100

# Only these node labels and relationship types are expected
# in the current Tamil Nadu Knowledge Graph.

NODE_LABELS = {
    "Scheme": "Scheme",
    "Department": "Department",
    "Beneficiary": "Beneficiary",
    "Benefit": "Benefit",
}

RELATIONSHIP_TYPES = {
    "OFFERS",
    "TARGETS",
    "PROVIDES",
}


# --------------------------------------------------
# 2. Load the existing NetworkX GraphML file
# --------------------------------------------------

def load_graphml():

    print("\n[1/6] Loading existing Knowledge Graph...")

    if not GRAPHML_FILE.exists():
        raise FileNotFoundError(
            f"GraphML file not found: {GRAPHML_FILE}"
        )

    graph = nx.read_graphml(GRAPHML_FILE)

    if not graph.is_directed():
        raise ValueError(
            "Expected a directed GraphML graph."
        )

    if graph.is_multigraph():
        raise ValueError(
            "This importer expects a directed graph without "
            "parallel edges (DiGraph)."
        )

    print("GraphML loaded successfully.")
    print("Source file:", GRAPHML_FILE)
    print("Nodes:", graph.number_of_nodes())
    print("Relationships:", graph.number_of_edges())

    return graph


# --------------------------------------------------
# 3. Prepare node data
# --------------------------------------------------

def prepare_nodes(graph):

    print("\n[2/6] Preparing graph nodes...")

    nodes_by_type = {
        node_type: []
        for node_type in NODE_LABELS
    }

    for node_id, attributes in graph.nodes(data=True):

        node_type = attributes.get("node_type")

        if node_type not in NODE_LABELS:
            raise ValueError(
                f"Unknown node type '{node_type}' "
                f"for GraphML node '{node_id}'."
            )

        properties = {}

        for key, value in attributes.items():

            if value is not None:
                properties[key] = value

        nodes_by_type[node_type].append({
            "graph_id": str(node_id),
            "properties": properties
        })

    for node_type, nodes in nodes_by_type.items():

        print(f"{node_type}: {len(nodes)}")

    return nodes_by_type


# --------------------------------------------------
# 4. Prepare relationship data
# --------------------------------------------------

def prepare_relationships(graph):

    print("\n[3/6] Preparing graph relationships...")

    relationships_by_type = {
        relationship_type: []
        for relationship_type in RELATIONSHIP_TYPES
    }

    for source_id, target_id, attributes in graph.edges(data=True):

        relationship_type = attributes.get("relationship")

        if relationship_type not in RELATIONSHIP_TYPES:
            raise ValueError(
                f"Unknown relationship type: "
                f"{relationship_type}"
            )

        properties = {}

        for key, value in attributes.items():

            if key != "relationship" and value is not None:
                properties[key] = value

        relationships_by_type[relationship_type].append({
            "source_id": str(source_id),
            "target_id": str(target_id),
            "properties": properties
        })

    for relationship_type, relationships in (
        relationships_by_type.items()
    ):

        print(
            f"{relationship_type}: {len(relationships)}"
        )

    return relationships_by_type


# --------------------------------------------------
# 5. Create a uniqueness constraint
# --------------------------------------------------

def create_constraints(driver):

    print("\n[4/6] Creating Neo4j constraints...")

    query = """
    CREATE CONSTRAINT graph_node_id_unique IF NOT EXISTS
    FOR (n:GraphNode)
    REQUIRE n.graph_id IS UNIQUE
    """

    with driver.session(database=NEO4J_DATABASE) as session:

        session.run(query).consume()

    print("Unique constraint created or already exists.")


# --------------------------------------------------
# 6. Import nodes into Neo4j
# --------------------------------------------------

def import_nodes(driver, nodes_by_type):

    print("\n[5/6] Importing nodes into Neo4j...")

    total_imported = 0

    with driver.session(database=NEO4J_DATABASE) as session:

        for node_type, nodes in nodes_by_type.items():

            if not nodes:
                continue

            label = NODE_LABELS[node_type]

            query = f"""
            UNWIND $rows AS row

            MERGE (n:GraphNode:{label} {{
                graph_id: row.graph_id
            }})

            SET n += row.properties
            """

            for start in range(0, len(nodes), BATCH_SIZE):

                batch = nodes[start:start + BATCH_SIZE]

                session.run(
                    query,
                    rows=batch
                ).consume()

                total_imported += len(batch)

            print(
                f"Imported {len(nodes)} {node_type} nodes."
            )

    print(
        f"\nTotal nodes processed: {total_imported}"
    )

    return total_imported


# --------------------------------------------------
# 7. Import relationships into Neo4j
# --------------------------------------------------

def import_relationships(driver, relationships_by_type):

    print("\n[6/6] Importing relationships into Neo4j...")

    total_imported = 0

    with driver.session(database=NEO4J_DATABASE) as session:

        for relationship_type, relationships in (
            relationships_by_type.items()
        ):

            if not relationships:
                continue

            # Relationship types are restricted to the
            # predefined whitelist above.

            query = f"""
            UNWIND $rows AS row

            MATCH (source:GraphNode {{
                graph_id: row.source_id
            }})

            MATCH (target:GraphNode {{
                graph_id: row.target_id
            }})

            MERGE (source)-[r:{relationship_type}]->(target)

            SET r += row.properties

            RETURN count(r) AS imported_count
            """

            for start in range(0, len(relationships), BATCH_SIZE):

                batch = relationships[
                    start:start + BATCH_SIZE
                ]

                result = session.run(
                    query,
                    rows=batch
                )

                record = result.single()

                imported_count = (
                    record["imported_count"]
                    if record else 0
                )

                if imported_count != len(batch):
                    raise RuntimeError(
                        f"Relationship import mismatch for "
                        f"{relationship_type}. "
                        f"Expected {len(batch)}, "
                        f"processed {imported_count}. "
                        "Check whether source and target nodes exist."
                    )

                total_imported += imported_count

            print(
                f"Imported {len(relationships)} "
                f"{relationship_type} relationships."
            )

    print(
        f"\nTotal relationships processed: {total_imported}"
    )

    return total_imported


# --------------------------------------------------
# 8. Verify imported data in Neo4j
# --------------------------------------------------

def verify_import(driver, expected_nodes, expected_relationships):

    print("\nVerifying Neo4j graph data...")
    print("=" * 55)

    with driver.session(database=NEO4J_DATABASE) as session:

        node_query = """
        MATCH (n:GraphNode)
        RETURN count(n) AS total_nodes
        """

        relationship_query = """
        MATCH (:GraphNode)-[r]->(:GraphNode)
        RETURN count(r) AS total_relationships
        """

        node_type_query = """
        MATCH (n:GraphNode)
        RETURN n.node_type AS node_type, count(n) AS total
        ORDER BY node_type
        """

        relationship_type_query = """
        MATCH (:GraphNode)-[r]->(:GraphNode)
        RETURN type(r) AS relationship_type, count(r) AS total
        ORDER BY relationship_type
        """

        node_record = session.run(
            node_query
        ).single()

        relationship_record = session.run(
            relationship_query
        ).single()

        actual_nodes = node_record["total_nodes"]

        actual_relationships = (
            relationship_record["total_relationships"]
        )

        print("\nNode counts:")

        for record in session.run(node_type_query):

            print(
                f"{record['node_type']}: {record['total']}"
            )

        print("\nRelationship counts:")

        for record in session.run(relationship_type_query):

            print(
                f"{record['relationship_type']}: "
                f"{record['total']}"
            )

        print("\nFinal verification:")
        print("-" * 55)

        print("Expected nodes        :", expected_nodes)
        print("Actual nodes           :", actual_nodes)

        print("Expected relationships :", expected_relationships)
        print("Actual relationships   :", actual_relationships)

        print("-" * 55)

        if (
            actual_nodes < expected_nodes
            or actual_relationships < expected_relationships
        ):

            print(
                "WARNING: Neo4j contains fewer nodes or "
                "relationships than the source graph."
            )

            return False

        print("Graph import verification successful!")

        return True


# --------------------------------------------------
# 9. Main application
# --------------------------------------------------

def main():

    driver = None

    try:

        print("=" * 60)
        print("TAMIL NADU KNOWLEDGE GRAPH")
        print("NETWORKX TO NEO4J AURADB IMPORT")
        print("=" * 60)

        # Step 1: Load source graph

        graph = load_graphml()

        # Step 2: Prepare nodes and relationships

        nodes_by_type = prepare_nodes(graph)

        relationships_by_type = prepare_relationships(graph)

        expected_nodes = graph.number_of_nodes()

        expected_relationships = graph.number_of_edges()

        # Step 3: Connect to Neo4j

        print("\nConnecting to Neo4j AuraDB...")

        driver = create_connection()

        driver.verify_connectivity()

        print("Neo4j connection successful!")

        # Step 4: Create constraint

        create_constraints(driver)

        # Step 5: Import nodes

        imported_nodes = import_nodes(
            driver,
            nodes_by_type
        )

        # Step 6: Import relationships

        imported_relationships = import_relationships(
            driver,
            relationships_by_type
        )

        if (
            imported_nodes != expected_nodes
            or imported_relationships != expected_relationships
        ):

            raise RuntimeError(
                "Source graph and processed import counts do not match."
            )

        # Step 7: Verify database

        verification_status = verify_import(
            driver,
            expected_nodes,
            expected_relationships
        )

        if verification_status:

            print("\n" + "=" * 60)
            print("KNOWLEDGE GRAPH IMPORT COMPLETED SUCCESSFULLY")
            print("=" * 60)

        else:

            print("\nImport completed, but verification needs attention.")

    except Exception as error:

        print("\nIMPORT FAILED")
        print("-" * 60)
        print("Error type:", type(error).__name__)
        print("Error:", error)
        print("-" * 60)

        sys.exit(1)

    finally:

        if driver is not None:

            driver.close()

            print("\nNeo4j connection closed.")


if __name__ == "__main__":
    main()
