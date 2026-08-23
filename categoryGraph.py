# Name: Latice Jordan
# Date: August 23, 2026
# Assignment: Neo4j CRUD Application
# Purpose: This program imports product review data from a JSON
# file into a Neo4j database and provides CRUD operations for
# Category, Product, Review, and Reviewer nodes and relationships.
# ============================================================

import json
from neo4j import GraphDatabase


# ============================================================
# CONNECTION INFORMATION
# ============================================================

URI = "bolt://localhost:7687"

# IMPORTANT:
# Replace YOUR_PASSWORD with your actual Neo4j password.
AUTH = ("neo4j", "password1")

JSON_FILE = r"C:\Users\Student\Desktop\Neo4j\dataset_en_dev (2).json"


# Create the Neo4j driver
print("Connecting to local Neo4j database...")
driver = GraphDatabase.driver(URI, auth=AUTH)


# ============================================================
# CREATE CATEGORY NODES
# ============================================================

def create_categories(session, category_list):

    print("\nCreating Category nodes...")

    for category in category_list:

        query = """
        MERGE (c:Category {name: $name})
        """

        session.run(query, name=category)

    print("Category nodes created.")


# ============================================================
# CREATE PRODUCT NODES
# ============================================================

def create_products(session, product_list):

    print("\nCreating Product nodes...")

    for product in product_list:

        query = """
        MERGE (p:Product {name: $name})
        """

        session.run(query, name=product)

    print("Product nodes created.")


# ============================================================
# CREATE REVIEW NODES
# ============================================================

def create_reviews(session, review_list):

    print("\nCreating Review nodes...")

    for review in review_list:

        query = """
        CREATE (r:Review {
            title: $title,
            content: $content,
            stars: $stars
        })
        """

        session.run(
            query,
            title=review["title"],
            content=review["content"],
            stars=review["stars"]
        )

    print("Review nodes created.")


# ============================================================
# CREATE REVIEWER NODES
# ============================================================

def create_reviewers(session, reviewer_list):

    print("\nCreating Reviewer nodes...")

    for reviewer in reviewer_list:

        query = """
        MERGE (r:Reviewer {name: $name})
        """

        session.run(query, name=reviewer)

    print("Reviewer nodes created.")


# ============================================================
# CREATE REVIEWER -> REVIEW RELATIONSHIPS
# ============================================================

def create_reviewer_relationships(session, relationship_list):

    print("\nCreating Reviewer to Review relationships...")

    for relationship in relationship_list:

        query = """
        MATCH (reviewer:Reviewer {name: $reviewer})
        MATCH (review:Review {title: $title})
        CREATE (reviewer)-[:WROTE]->(review)
        """

        session.run(
            query,
            reviewer=relationship["reviewer"],
            title=relationship["title"]
        )

    print("Reviewer relationships created.")


# ============================================================
# CREATE PRODUCT -> CATEGORY RELATIONSHIPS
# ============================================================

def create_product_category_relationships(session, relationship_list):

    print("\nCreating Product to Category relationships...")

    for relationship in relationship_list:

        query = """
        MATCH (product:Product {name: $product})
        MATCH (category:Category {name: $category})
        MERGE (product)-[:CLASSIFIED_AS]->(category)
        """

        session.run(
            query,
            product=relationship["product"],
            category=relationship["category"]
        )

    print("Product/Category relationships created.")


# ============================================================
# CREATE PRODUCT -> REVIEW RELATIONSHIPS
# ============================================================

def create_product_review_relationships(session, relationship_list):

    print("\nCreating Product to Review relationships...")

    for relationship in relationship_list:

        query = """
        MATCH (product:Product {name: $product})
        MATCH (review:Review {title: $title})
        CREATE (product)-[:HAS_REVIEW]->(review)
        """

        session.run(
            query,
            product=relationship["product"],
            title=relationship["title"]
        )

    print("Product/Review relationships created.")


# ============================================================
# IMPORT JSON DATA
# ============================================================

def import_json_data(session):

    print("\nImporting data from JSON file...")

    category_list = set()
    product_list = set()
    reviewer_list = set()

    reviewer_relationships = []
    category_relationships = []
    review_relationships = []

    with open(JSON_FILE, "r", encoding="utf-8") as file:

        for line in file:

            try:
                data = json.loads(line)

                category = data.get("product_category")
                product = data.get("product_id")

                reviewer = (
                    data.get("reviewer_id")
                    or data.get("reviewer")
                    or data.get("reviewer_name")
                )

                title = data.get("review_title", "")
                content = data.get("review_body", "")
                stars = data.get("star_rating", 0)

                # Add category to category list
                if category:
                    category_list.add(category)

                # Add product to product list
                if product:
                    product_list.add(product)

                # Add reviewer to reviewer list
                if reviewer:
                    reviewer_list.add(reviewer)

                # Store relationship information
                if reviewer and title:
                    reviewer_relationships.append({
                        "reviewer": reviewer,
                        "title": title
                    })

                if product and category:
                    category_relationships.append({
                        "product": product,
                        "category": category
                    })

                if product and title:
                    review_relationships.append({
                        "product": product,
                        "title": title
                    })

            except json.JSONDecodeError:
                continue

    # Create the nodes
    create_categories(session, category_list)
    create_products(session, product_list)
    create_reviewers(session, reviewer_list)

    # Reviews are created separately because each review contains
    # multiple properties.
    print("\nCreating Review nodes...")

    with open(JSON_FILE, "r", encoding="utf-8") as file:

        for line in file:

            try:
                data = json.loads(line)

                title = data.get("review_title", "")
                content = data.get("review_body", "")
                stars = data.get("star_rating", 0)

                if title:

                    query = """
                    CREATE (r:Review {
                        title: $title,
                        content: $content,
                        stars: $stars
                    })
                    """

                    session.run(
                        query,
                        title=title,
                        content=content,
                        stars=stars
                    )

            except json.JSONDecodeError:
                continue

    # Create relationships
    create_product_category_relationships(
        session,
        category_relationships
    )

    create_product_review_relationships(
        session,
        review_relationships
    )

    create_reviewer_relationships(
        session,
        reviewer_relationships
    )

    print("\nJSON import complete.")


# ============================================================
# CREATE USER NODE
# ============================================================

def create_user_node(session):

    print("\nChoose a node type:")
    print("1. Category")
    print("2. Product")
    print("3. Review")
    print("4. Reviewer")

    choice = input("Enter your choice: ")

    if choice == "1":

        name = input("Enter category name: ")

        query = """
        CREATE (n:Category {name: $name})
        RETURN n
        """

        session.run(query, name=name)

        print("Category node created.")

    elif choice == "2":

        name = input("Enter product name: ")

        query = """
        CREATE (n:Product {name: $name})
        RETURN n
        """

        session.run(query, name=name)

        print("Product node created.")

    elif choice == "3":

        title = input("Enter review title: ")
        content = input("Enter review content: ")
        stars = int(input("Enter star rating: "))

        query = """
        CREATE (n:Review {
            title: $title,
            content: $content,
            stars: $stars
        })
        RETURN n
        """

        session.run(
            query,
            title=title,
            content=content,
            stars=stars
        )

        print("Review node created.")

    elif choice == "4":

        name = input("Enter reviewer ID/name: ")

        query = """
        CREATE (n:Reviewer {name: $name})
        RETURN n
        """

        session.run(query, name=name)

        print("Reviewer node created.")

    else:

        print("Invalid choice.")


# ============================================================
# CREATE USER RELATIONSHIP
# ============================================================

def create_user_relationship(session):

    print("\nChoose relationship:")
    print("1. Product -> Category")
    print("2. Product -> Review")

    choice = input("Enter your choice: ")

    if choice == "1":

        product = input("Enter product name: ")
        category = input("Enter category name: ")

        query = """
        MATCH (p:Product {name: $product})
        MATCH (c:Category {name: $category})
        CREATE (p)-[:CLASSIFIED_AS]->(c)
        """

        session.run(
            query,
            product=product,
            category=category
        )

        print("Product/Category relationship created.")

    elif choice == "2":

        product = input("Enter product name: ")
        title = input("Enter review title: ")

        query = """
        MATCH (p:Product {name: $product})
        MATCH (r:Review {title: $title})
        CREATE (p)-[:HAS_REVIEW]->(r)
        """

        session.run(
            query,
            product=product,
            title=title
        )

        print("Product/Review relationship created.")

    else:

        print("Invalid choice.")


# ============================================================
# COUNT PRODUCTS BY CATEGORY
# ============================================================

def count_products_by_category(session):

    category = input("\nEnter category name: ")

    query = """
    MATCH (p:Product)-[:CLASSIFIED_AS]->(c:Category {name: $category})
    RETURN count(p) AS product_count
    """

    result = session.run(query, category=category)

    record = result.single()

    print(
        "\nCategory:",
        category,
        "| Product count:",
        record["product_count"]
    )


# ============================================================
# COUNT REVIEWS BY REVIEWER
# ============================================================

def count_reviews_by_reviewer(session):

    reviewer = input("\nEnter reviewer ID/name: ")

    query = """
    MATCH (r:Reviewer {name: $reviewer})-[:WROTE]->(review:Review)
    RETURN count(review) AS review_count
    """

    result = session.run(query, reviewer=reviewer)

    record = result.single()

    print(
        "\nReviewer:",
        reviewer,
        "| Review count:",
        record["review_count"]
    )


# ============================================================
# DELETE CATEGORY
# ============================================================

def delete_category(session):

    category = input("\nEnter category name to delete: ")

    query = """
    MATCH (c:Category {name: $category})
    DETACH DELETE c
    """

    session.run(query, category=category)

    print("Category deleted.")


# ============================================================
# READ / DISPLAY ALL DATA
# ============================================================

def display_all_data(session):

    query = """
    MATCH (n)
    RETURN n
    LIMIT 50
    """

    result = session.run(query)

    print("\nDatabase nodes:")

    for record in result:

        print(record["n"])


# ============================================================
# UPDATE PRODUCT
# ============================================================

def update_product(session):

    old_name = input("\nEnter the current product name: ")
    new_name = input("Enter the new product name: ")

    query = """
    MATCH (p:Product {name: $old_name})
    SET p.name = $new_name
    RETURN p
    """

    result = session.run(
        query,
        old_name=old_name,
        new_name=new_name
    )

    if result.single():

        print("Product updated successfully.")

    else:

        print("Product not found.")


# ============================================================
# DELETE ALL RELATIONSHIPS
# ============================================================

def delete_all_relationships(session):

    query = """
    MATCH ()-[r]-()
    DELETE r
    """

    session.run(query)

    print("\nAll relationships deleted.")


# ============================================================
# DELETE ALL NODES
# ============================================================

def delete_all_nodes(session):

    query = """
    MATCH (n)
    DETACH DELETE n
    """

    session.run(query)

    print("\nAll nodes deleted.")


# ============================================================
# MAIN MENU
# ============================================================

def main():

    with driver.session() as session:

        while True:

            print("\n======================================")
            print("       NEO4J CRUD APPLICATION")
            print("======================================")

            print("1. Import JSON data")
            print("2. Create a node")
            print("3. Create a relationship")
            print("4. Display all nodes")
            print("5. Update a Product")
            print("6. Count Products by Category")
            print("7. Count Reviews by Reviewer")
            print("8. Delete a Category")
            print("9. Delete all relationships")
            print("10. Delete all nodes")
            print("11. Exit")

            choice = input("\nEnter your choice: ")

            if choice == "1":

                import_json_data(session)

            elif choice == "2":

                create_user_node(session)

            elif choice == "3":

                create_user_relationship(session)

            elif choice == "4":

                display_all_data(session)

            elif choice == "5":

                update_product(session)

            elif choice == "6":

                count_products_by_category(session)

            elif choice == "7":

                count_reviews_by_reviewer(session)

            elif choice == "8":

                delete_category(session)

            elif choice == "9":

                delete_all_relationships(session)

            elif choice == "10":

                delete_all_nodes(session)

            elif choice == "11":

                print("\nExiting program...")

                break

            else:

                print("\nInvalid selection. Please try again.")


# ============================================================
# START PROGRAM
# ============================================================

try:

    driver.verify_connectivity()

    print("Neo4j connection successful.")

    main()

finally:

    driver.close()

    print("Neo4j connection closed.")
