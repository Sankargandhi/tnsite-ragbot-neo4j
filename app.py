
import streamlit as st
import pandas as pd

from neo4j_connection import create_connection
from neo4j_queries import Neo4jQueries


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Tamil Nadu Knowledge Graph",
    page_icon="🌾",
    layout="wide"
)


# --------------------------------------------------
# NEO4J CONNECTION
# --------------------------------------------------

@st.cache_resource
def get_neo4j_driver():
    driver = create_connection()
    driver.verify_connectivity()
    return driver


@st.cache_resource
def get_graph_service():
    driver = get_neo4j_driver()
    return Neo4jQueries(driver)


# --------------------------------------------------
# REUSABLE DISPLAY FUNCTION
# --------------------------------------------------

def display_schemes(schemes):

    if not schemes:
        st.warning("No matching schemes found.")
        return

    st.success(f"Found {len(schemes)} scheme(s).")

    for index, scheme in enumerate(schemes):

        with st.expander(
            f"{index + 1}. {scheme.get('name', 'Unnamed Scheme')}"
        ):

            st.write("**Scheme ID:**", scheme.get("scheme_id", "N/A"))

            st.write(
                "**Description:**",
                scheme.get("description") or "No description available."
            )

            if scheme.get("department"):
                st.write("**Department:**", scheme["department"])

            if scheme.get("beneficiary"):
                st.write("**Beneficiary:**", scheme["beneficiary"])

            if scheme.get("benefit"):
                st.write("**Benefit:**", scheme["benefit"])

            source_url = scheme.get("source_url")

            if source_url:
                st.link_button(
                    "View Government Source",
                    source_url
                )

            graph_id = scheme.get("graph_id")

            if graph_id:
                if st.button(
                    "Explore Relationships",
                    key=f"explore_{index}_{graph_id}"
                ):
                    st.session_state["selected_graph_id"] = graph_id
                    st.session_state["page"] = "Scheme Details"
                    st.rerun()


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("🌾 Tamil Nadu Government Schemes")
st.subheader("Knowledge Graph Explorer")

st.markdown(
    """
    Explore government schemes, departments, beneficiaries
    and benefits using a Neo4j-powered Knowledge Graph.
    """
)

st.divider()


# --------------------------------------------------
# INITIALIZE CONNECTION
# --------------------------------------------------

try:
    graph = get_graph_service()

except Exception as error:
    st.error("Unable to connect to Neo4j AuraDB.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

menu_options = [
    "Dashboard",
    "All Schemes",
    "Search Scheme",
    "Department Explorer",
    "Beneficiary Explorer",
    "Benefit Explorer",
    "Scheme Details"
]

if "page" not in st.session_state:
    st.session_state["page"] = "Dashboard"

selected_page = st.sidebar.radio(
    "Select an operation",
    menu_options,
    index=menu_options.index(st.session_state["page"])
)

st.session_state["page"] = selected_page


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if selected_page == "Dashboard":

    st.header("Knowledge Graph Dashboard")

    stats = graph.get_dashboard_stats()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Government Schemes",
        stats["total_schemes"]
    )

    col2.metric(
        "Total Graph Nodes",
        stats["total_nodes"]
    )

    col3.metric(
        "Relationships",
        stats["total_relationships"]
    )

    st.divider()

    st.subheader("Knowledge Graph Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Departments**")

        departments = graph.get_departments()

        for department in departments:
            st.write("•", department["name"])

    with col2:
        st.write("**Beneficiaries**")

        beneficiaries = graph.get_beneficiaries()

        for beneficiary in beneficiaries:
            st.write("•", beneficiary["name"])

    st.subheader("Available Benefits")

    benefits = graph.get_benefits()

    for benefit in benefits:
        st.write("•", benefit["name"])


# --------------------------------------------------
# ALL SCHEMES
# --------------------------------------------------

elif selected_page == "All Schemes":

    st.header("All Government Schemes")

    schemes = graph.get_all_schemes()

    display_schemes(schemes)


# --------------------------------------------------
# SEARCH SCHEME
# --------------------------------------------------

elif selected_page == "Search Scheme":

    st.header("Search Government Schemes")

    search_text = st.text_input(
        "Enter scheme name or scheme ID",
        placeholder="Example: Training to Farmers"
    )

    if st.button("Search Schemes"):

        if search_text.strip():

            schemes = graph.search_schemes(search_text)

            display_schemes(schemes)

        else:
            st.warning("Please enter a scheme name or ID.")


# --------------------------------------------------
# DEPARTMENT EXPLORER
# --------------------------------------------------

elif selected_page == "Department Explorer":

    st.header("Explore Schemes by Department")

    departments = graph.get_departments()

    department_names = [
        item["name"] for item in departments
    ]

    if department_names:

        selected_department = st.selectbox(
            "Select Department",
            department_names
        )

        if st.button("Find Schemes"):

            schemes = graph.find_schemes_by_department(
                selected_department
            )

            display_schemes(schemes)

    else:
        st.warning("No departments found.")


# --------------------------------------------------
# BENEFICIARY EXPLORER
# --------------------------------------------------

elif selected_page == "Beneficiary Explorer":

    st.header("Explore Schemes by Beneficiary")

    beneficiaries = graph.get_beneficiaries()

    beneficiary_names = [
        item["name"] for item in beneficiaries
    ]

    if beneficiary_names:

        selected_beneficiary = st.selectbox(
            "Select Beneficiary",
            beneficiary_names
        )

        if st.button("Find Schemes"):

            schemes = graph.find_schemes_by_beneficiary(
                selected_beneficiary
            )

            display_schemes(schemes)

    else:
        st.warning("No beneficiaries found.")


# --------------------------------------------------
# BENEFIT EXPLORER
# --------------------------------------------------

elif selected_page == "Benefit Explorer":

    st.header("Explore Schemes by Benefit")

    benefits = graph.get_benefits()

    benefit_names = [
        item["name"] for item in benefits
    ]

    if benefit_names:

        selected_benefit = st.selectbox(
            "Select Benefit",
            benefit_names
        )

        if st.button("Find Schemes"):

            schemes = graph.find_schemes_by_benefit(
                selected_benefit
            )

            display_schemes(schemes)

    else:
        st.warning("No benefits found.")


# --------------------------------------------------
# SCHEME DETAILS
# --------------------------------------------------

elif selected_page == "Scheme Details":

    st.header("Explore Scheme Relationships")

    schemes = graph.get_all_schemes()

    scheme_options = {
        f"{item['name']} (ID: {item['scheme_id']})":
        item["graph_id"]
        for item in schemes
    }

    if scheme_options:

        option_labels = list(scheme_options.keys())

        default_index = 0

        selected_graph_id = st.session_state.get(
            "selected_graph_id"
        )

        if selected_graph_id in scheme_options.values():
            default_index = list(
                scheme_options.values()
            ).index(selected_graph_id)

        selected_scheme = st.selectbox(
            "Select a Scheme",
            option_labels,
            index=default_index
        )

        if st.button("Explore Scheme"):

            graph_id = scheme_options[selected_scheme]

            details = graph.get_scheme_details(graph_id)

            if details:

                st.success("Scheme details retrieved.")

                st.subheader(details["name"])

                st.write(
                    "**Scheme ID:**",
                    details["scheme_id"]
                )

                st.write(
                    "**Description:**",
                    details["description"] or "Not available"
                )

                st.divider()

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write("**Departments**")

                    for department in details["departments"]:
                        st.write("•", department)

                with col2:
                    st.write("**Beneficiaries**")

                    for beneficiary in details["beneficiaries"]:
                        st.write("•", beneficiary)

                with col3:
                    st.write("**Benefits**")

                    for benefit in details["benefits"]:
                        st.write("•", benefit)

                if details["source_url"]:
                    st.link_button(
                        "View Government Source",
                        details["source_url"]
                    )

            else:
                st.warning("Scheme details not found.")

    else:
        st.warning("No schemes available in Neo4j.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Tamil Nadu Knowledge Graph | Python + Streamlit + Neo4j AuraDB"
)
