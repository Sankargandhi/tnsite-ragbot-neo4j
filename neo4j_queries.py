
from neo4j_connection import create_connection, NEO4J_DATABASE


class Neo4jQueries:
    """
    Provides query operations for the Tamil Nadu Knowledge Graph.
    All queries are executed against Neo4j AuraDB.
    """

    def __init__(self, driver):
        self.driver = driver
        self.database = NEO4J_DATABASE

    def execute_query(self, query, parameters=None):
        """Execute a Cypher query and return records as dictionaries."""

        with self.driver.session(database=self.database) as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def get_dashboard_stats(self):
        """Return counts of schemes, nodes and relationships."""

        query = """
        MATCH (n:GraphNode)
        WITH count(n) AS total_nodes

        MATCH (s:GraphNode:Scheme)
        WITH total_nodes, count(s) AS total_schemes

        MATCH (:GraphNode)-[r]->(:GraphNode)
        RETURN
            total_nodes,
            total_schemes,
            count(r) AS total_relationships
        """

        records = self.execute_query(query)
        return records[0] if records else {
            "total_nodes": 0,
            "total_schemes": 0,
            "total_relationships": 0
        }

    def get_all_schemes(self):
        """Retrieve all schemes."""

        query = """
        MATCH (s:GraphNode:Scheme)
        RETURN
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url
        ORDER BY s.name
        """

        return self.execute_query(query)

    def search_schemes(self, search_text):
        """Search schemes by name or scheme ID."""

        query = """
        MATCH (s:GraphNode:Scheme)
        WHERE
            toLower(s.name) CONTAINS toLower($search_text)
            OR toString(s.scheme_id) CONTAINS $search_text
        RETURN
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url
        ORDER BY s.name
        LIMIT 100
        """

        return self.execute_query(
            query,
            {"search_text": search_text.strip()}
        )

    def get_departments(self):
        """Retrieve distinct departments."""

        query = """
        MATCH (d:GraphNode:Department)
        RETURN d.name AS name
        ORDER BY name
        """

        return self.execute_query(query)

    def find_schemes_by_department(self, department_name):
        """Find schemes offered by a department."""

        query = """
        MATCH (d:GraphNode:Department)-[:OFFERS]->(s:GraphNode:Scheme)
        WHERE toLower(d.name) CONTAINS toLower($department_name)
        RETURN
            d.name AS department,
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url
        ORDER BY s.name
        """

        return self.execute_query(
            query,
            {"department_name": department_name.strip()}
        )

    def get_beneficiaries(self):
        """Retrieve distinct beneficiaries."""

        query = """
        MATCH (b:GraphNode:Beneficiary)
        RETURN b.name AS name
        ORDER BY name
        """

        return self.execute_query(query)

    def find_schemes_by_beneficiary(self, beneficiary_name):
        """Find schemes targeting a beneficiary."""

        query = """
        MATCH (s:GraphNode:Scheme)-[:TARGETS]->(b:GraphNode:Beneficiary)
        WHERE toLower(b.name) CONTAINS toLower($beneficiary_name)
        RETURN
            b.name AS beneficiary,
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url
        ORDER BY s.name
        """

        return self.execute_query(
            query,
            {"beneficiary_name": beneficiary_name.strip()}
        )

    def get_benefits(self):
        """Retrieve distinct benefit types."""

        query = """
        MATCH (b:GraphNode:Benefit)
        RETURN b.name AS name
        ORDER BY name
        """

        return self.execute_query(query)

    def find_schemes_by_benefit(self, benefit_name):
        """Find schemes providing a particular benefit."""

        query = """
        MATCH (s:GraphNode:Scheme)-[:PROVIDES]->(b:GraphNode:Benefit)
        WHERE toLower(b.name) CONTAINS toLower($benefit_name)
        RETURN
            b.name AS benefit,
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url
        ORDER BY s.name
        """

        return self.execute_query(
            query,
            {"benefit_name": benefit_name.strip()}
        )

    def get_scheme_details(self, graph_id):
        """Retrieve a scheme and its connected graph entities."""

        query = """
        MATCH (s:GraphNode:Scheme {graph_id: $graph_id})

        OPTIONAL MATCH (d:GraphNode:Department)-[:OFFERS]->(s)
        OPTIONAL MATCH (s)-[:TARGETS]->(b:GraphNode:Beneficiary)
        OPTIONAL MATCH (s)-[:PROVIDES]->(f:GraphNode:Benefit)

        RETURN
            s.graph_id AS graph_id,
            s.scheme_id AS scheme_id,
            s.name AS name,
            s.description AS description,
            s.source_url AS source_url,
            collect(DISTINCT d.name) AS departments,
            collect(DISTINCT b.name) AS beneficiaries,
            collect(DISTINCT f.name) AS benefits
        """

        records = self.execute_query(
            query,
            {"graph_id": graph_id}
        )

        return records[0] if records else None


def main():
    """Test the Neo4j query operations independently."""

    driver = None

    try:
        print("=" * 55)
        print("TAMIL NADU KNOWLEDGE GRAPH")
        print("NEO4J QUERY TEST")
        print("=" * 55)

        driver = create_connection()
        driver.verify_connectivity()

        print("\nNeo4j connection successful!")

        graph = Neo4jQueries(driver)

        stats = graph.get_dashboard_stats()

        print("\nGraph Summary")
        print("-" * 40)
        print("Total Schemes       :", stats["total_schemes"])
        print("Total Nodes         :", stats["total_nodes"])
        print("Total Relationships :", stats["total_relationships"])

        print("\nAvailable Departments")
        print("-" * 40)

        for department in graph.get_departments():
            print("-", department["name"])

        print("\nAvailable Beneficiaries")
        print("-" * 40)

        for beneficiary in graph.get_beneficiaries():
            print("-", beneficiary["name"])

        print("\nAvailable Benefits")
        print("-" * 40)

        for benefit in graph.get_benefits():
            print("-", benefit["name"])

        print("\nNeo4j query tests completed successfully.")

    except Exception as error:
        print("\nQuery test failed.")
        print("Error:", error)

    finally:
        if driver is not None:
            driver.close()
            print("\nNeo4j connection closed.")


if __name__ == "__main__":
    main()
